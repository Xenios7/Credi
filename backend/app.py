# app.py
import os
import sys
import json
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.responses import JSONResponse
from sqlalchemy.orm import Session

from credi_tx_classifier import (
    load_model, train_model, save_model, predict_one,
    DEMO, RULES, normalize
)
from database import (
    SessionLocal,
    seed_data,
    get_user,
    User,
    Category,
    Card,
    CardCategoryMetric,
    DailyMetric,
    Goal,
    Challenge,
    Warning,
    Suggestion,
    Attention,
    Transaction,
    TransactionType,
    ChallengeType,
)

MODEL_PATH = os.getenv("MODEL_PATH", "credi_tx_model.joblib")
MEMORY_PATH = os.getenv("MEMORY_PATH", "merchant_memory.json")

app = FastAPI(title="Credi ML Service", version="1.0.0")

DEFAULT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:8081",
    "http://127.0.0.1:8081",
]

frontend_origins = os.getenv("FRONTEND_ORIGINS")
allowed_origins = (
    [origin.strip() for origin in frontend_origins.split(",") if origin.strip()]
    if frontend_origins
    else DEFAULT_ORIGINS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_model_lock = threading.Lock()
_model = None  # lazy-loaded
_memory: Dict[str, str] = {}  # substring -> category


def _load_memory():
    global _memory
    if os.path.exists(MEMORY_PATH):
        try:
            _memory = json.load(open(MEMORY_PATH, "r", encoding="utf-8"))
        except Exception:
            _memory = {}
    else:
        _memory = {}


def _save_memory():
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(_memory, f, ensure_ascii=False, indent=2)


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_model():
    global _model
    with _model_lock:
        if _model is not None:
            return _model
        # Try to load, else train on DEMO
        try:
            _model = load_model(MODEL_PATH)
            return _model
        except Exception:
            pass
        # Train a demo model
        _model, _ = train_model(DEMO, verbose=False)
        save_model(_model, MODEL_PATH)
        return _model


@app.on_event("startup")
def startup():
    force_seed = os.getenv("CREDI_FORCE_SEED", "0") == "1"
    seed_data(force=force_seed)
    _ensure_model()
    _load_memory()


class PredictRequest(BaseModel):
    texts: List[str] = Field(..., description="Transaction descriptions to categorize")
    uncertain_threshold: float = Field(0.60, ge=0, le=1)
    # Optional: include dcInd if you want to downgrade credits/refunds in your frontend logic
    dcInd: Optional[List[Optional[str]]] = None  # "DEBIT" | "CREDIT" | None


class PredictItem(BaseModel):
    text: str
    category: str
    confidence: float
    top: List[List[Any]]  # [[cat, prob], ...]
    rationale: Optional[str] = None  # simple why (rule hit), if available


class DailyPoint(BaseModel):
    day: int
    amount: float


class CardCategoryOut(BaseModel):
    key: str
    label: str
    icon: Optional[str] = None
    total: float
    budgetCap: Optional[float] = None


class CardOut(BaseModel):
    id: str
    name: str
    lastMonthTotal: float
    thisMonthTotal: float
    dailySeriesLastMonth: List[DailyPoint]
    dailySeriesThisMonth: List[DailyPoint]
    categories: List[CardCategoryOut]


class ScoreOut(BaseModel):
    overall: float
    monthly: float
    trend: str
    delta: float
    streakDays: int


class GoalOut(BaseModel):
    id: int
    title: str
    targetAmount: float
    savedAmount: float
    etaDays: int
    active: bool


class ChallengeOut(BaseModel):
    id: int
    code: str
    title: str
    points: int
    status: str
    dayProgress: int
    dayTarget: int
    streakDays: int
    type: str


class TransactionOut(BaseModel):
    id: int
    cardId: str
    categoryKey: str
    amount: float
    description: str
    type: str
    occurredAt: datetime


class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Positive monetary amount")
    cardId: str = Field(..., description="Card identifier")
    categoryKey: str = Field(..., description="Category key")
    description: Optional[str] = Field(None, description="Optional transaction description")


class ChallengeTriggerRequest(BaseModel):
    progressIncrement: int = Field(1, ge=1, le=10, description="How many days/progress points to add")


class WarningOut(BaseModel):
    id: int
    title: str
    description: str
    severity: str


class SuggestionOut(BaseModel):
    id: int
    title: str
    detail: str
    expectedImpact: Optional[str] = None


class AttentionOut(BaseModel):
    id: int
    code: str
    title: str
    detail: str
    risk: str


class DashboardResponse(BaseModel):
    score: ScoreOut
    cards: List[CardOut]
    goals: List[GoalOut]
    challenges: List[ChallengeOut]
    warnings: List[WarningOut]
    suggestions: List[SuggestionOut]
    attentions: List[AttentionOut]
    transactions: List[TransactionOut]


class TransactionMutationResponse(BaseModel):
    transaction: TransactionOut
    score: ScoreOut
    cards: List[CardOut]
    challenges: List[ChallengeOut]


class ChallengeTriggerResponse(BaseModel):
    challenge: ChallengeOut
    score: ScoreOut
    challenges: List[ChallengeOut]


class GoalCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    targetAmount: float = Field(..., gt=0)
    savedAmount: float = Field(0, ge=0)
    etaDays: int = Field(30, ge=1)
    active: bool = True


class GoalUpdateSavedAmount(BaseModel):
    savedAmount: float = Field(..., ge=0)
    active: Optional[bool] = None


class GoalMutationResponse(BaseModel):
    goal: GoalOut
    goals: List[GoalOut]
    score: ScoreOut
    cards: List[CardOut]
    warnings: List[WarningOut]
    suggestions: List[SuggestionOut]
    attentions: List[AttentionOut]


def _clamp(value: float, low: float, high: float) -> float:
    return float(max(low, min(high, value)))


def _map_score(user: User) -> ScoreOut:
    return ScoreOut(
        overall=round(user.overall_score, 2),
        monthly=round(user.monthly_score, 2),
        trend=user.trend,
        delta=round(user.delta, 2),
        streakDays=user.streak_days,
    )


def _map_card(card: Card) -> CardOut:
    last_month = sorted(
        (DailyPoint(day=metric.day, amount=round(metric.amount, 2))
         for metric in card.daily_metrics if metric.period == "last_month"),
        key=lambda p: p.day,
    )
    this_month = sorted(
        (DailyPoint(day=metric.day, amount=round(metric.amount, 2))
         for metric in card.daily_metrics if metric.period == "this_month"),
        key=lambda p: p.day,
    )
    categories = sorted(
        (
            CardCategoryOut(
                key=metric.category.key,
                label=metric.category.label,
                icon=metric.category.icon,
                total=round(metric.total, 2),
                budgetCap=round(metric.budget_cap, 2) if metric.budget_cap is not None else None,
            )
            for metric in card.category_metrics
        ),
        key=lambda m: m.key,
    )
    return CardOut(
        id=card.id,
        name=card.name,
        lastMonthTotal=round(card.last_month_total, 2),
        thisMonthTotal=round(card.this_month_total, 2),
        dailySeriesLastMonth=last_month,
        dailySeriesThisMonth=this_month,
        categories=categories,
    )


def _map_goal(goal: Goal) -> GoalOut:
    return GoalOut(
        id=goal.id,
        title=goal.title,
        targetAmount=round(goal.target_amount, 2),
        savedAmount=round(goal.saved_amount, 2),
        etaDays=goal.eta_days,
        active=goal.active,
    )


def _map_challenge(challenge: Challenge) -> ChallengeOut:
    return ChallengeOut(
        id=challenge.id,
        code=challenge.code,
        title=challenge.title,
        points=challenge.points,
        status=challenge.status,
        dayProgress=challenge.day_progress,
        dayTarget=challenge.day_target,
        streakDays=challenge.streak_days,
        type=challenge.type.value,
    )


def _map_warning(warning: Warning) -> WarningOut:
    return WarningOut(
        id=warning.id,
        title=warning.title,
        description=warning.description,
        severity=warning.severity,
    )


def _map_suggestion(suggestion: Suggestion) -> SuggestionOut:
    return SuggestionOut(
        id=suggestion.id,
        title=suggestion.title,
        detail=suggestion.detail,
        expectedImpact=suggestion.expected_impact,
    )


def _map_attention(attention: Attention) -> AttentionOut:
    return AttentionOut(
        id=attention.id,
        code=attention.code,
        title=attention.title,
        detail=attention.detail,
        risk=attention.risk,
    )


def _map_transaction(tx: Transaction) -> TransactionOut:
    return TransactionOut(
        id=tx.id,
        cardId=tx.card_id,
        categoryKey=tx.category.key,
        amount=round(tx.amount, 2),
        description=tx.description,
        type=tx.type.value,
        occurredAt=tx.occurred_at,
    )


def _map_cards(session: Session) -> List[CardOut]:
    return [_map_card(card) for card in session.query(Card).order_by(Card.id).all()]


def _map_challenges(session: Session) -> List[ChallengeOut]:
    return [_map_challenge(challenge) for challenge in session.query(Challenge).order_by(Challenge.id).all()]


def _map_goals(session: Session) -> List[GoalOut]:
    return [_map_goal(goal) for goal in session.query(Goal).order_by(Goal.id).all()]


def _calculate_transaction_delta(amount: float, tx_type: TransactionType) -> float:
    base = min(15.0, max(0.5, amount / 100))
    if tx_type == TransactionType.debit:
        base = -base
    return round(base, 2)


def _apply_score_delta(user: User, delta: float) -> None:
    user.overall_score = _clamp(user.overall_score + delta, 300, 900)
    user.monthly_score = _clamp(user.monthly_score + delta / 2, 0, 100)
    user.delta = round(delta, 2)
    user.trend = "up" if delta >= 0 else "down"
    user.last_score_update = datetime.utcnow()


def _update_daily_metric(session: Session, card: Card, amount: float, tx_type: TransactionType) -> None:
    today = datetime.utcnow()
    metric = (
        session.query(DailyMetric)
        .filter(
            DailyMetric.card_id == card.id,
            DailyMetric.period == "this_month",
            DailyMetric.day == today.day,
        )
        .one_or_none()
    )
    if metric is None:
        metric = DailyMetric(card_id=card.id, period="this_month", day=today.day, amount=0.0)
    if tx_type == TransactionType.debit:
        metric.amount = round(metric.amount + amount, 2)
    else:
        metric.amount = round(max(0.0, metric.amount - amount), 2)
    session.add(metric)


def _handle_transaction_effects(
    session: Session, user: User, card: Card, category: Category, amount: float, tx_type: TransactionType
) -> float:
    delta = _calculate_transaction_delta(amount, tx_type)
    _apply_score_delta(user, delta)
    if tx_type == TransactionType.debit:
        card.this_month_total = round(card.this_month_total + amount, 2)
    else:
        card.this_month_total = round(max(0.0, card.this_month_total - amount), 2)
    session.add(card)
    session.add(user)
    _update_daily_metric(session, card, amount, tx_type)
    _update_category_metric(session, card, category, amount, tx_type)
    return delta


def _update_category_metric(
    session: Session, card: Card, category: Category, amount: float, tx_type: TransactionType
) -> None:
    metric = (
        session.query(CardCategoryMetric)
        .filter(
            CardCategoryMetric.card_id == card.id,
            CardCategoryMetric.category_id == category.id,
        )
        .one_or_none()
    )
    if metric is None:
        metric = CardCategoryMetric(
            card_id=card.id,
            category_id=category.id,
            total=0.0,
            budget_cap=None,
        )
    if tx_type == TransactionType.debit:
        metric.total = round(metric.total + amount, 2)
    else:
        metric.total = round(max(0.0, metric.total - amount), 2)
    session.add(metric)


def _create_transaction(session: Session, payload: TransactionCreate, tx_type: TransactionType) -> tuple[Transaction, User, Card, Category]:
    user = get_user(session)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    card = session.get(Card, payload.cardId)
    if card is None:
        raise HTTPException(status_code=404, detail=f"Card '{payload.cardId}' not found")

    category = (
        session.query(Category)
        .filter(Category.key == payload.categoryKey)
        .one_or_none()
    )
    if category is None:
        raise HTTPException(status_code=404, detail=f"Category '{payload.categoryKey}' not found")

    description = payload.description
    if not description:
        description = "Credit transaction" if tx_type == TransactionType.credit else "Debit transaction"

    tx = Transaction(
        user_id=user.id,
        card_id=card.id,
        category_id=category.id,
        amount=round(payload.amount, 2),
        description=description,
        type=tx_type,
        occurred_at=datetime.utcnow(),
    )
    session.add(tx)
    session.flush()

    _handle_transaction_effects(session, user, card, category, tx.amount, tx_type)

    session.flush()
    session.refresh(tx)
    return tx, user, card, category


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": _model is not None, "memory_rules": len(_memory)}


@app.get("/categories")
def categories(db: Session = Depends(get_db)):
    items = db.query(Category).order_by(Category.key).all()
    return {
        "categories": [item.key for item in items],
        "details": [
            {"key": item.key, "label": item.label, "icon": item.icon}
            for item in items
        ],
    }


@app.get("/score", response_model=ScoreOut)
def score(db: Session = Depends(get_db)):
    user = get_user(db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return _map_score(user)


@app.get("/cards", response_model=List[CardOut])
def cards(db: Session = Depends(get_db)):
    return _map_cards(db)


@app.get("/goals", response_model=List[GoalOut])
def goals(db: Session = Depends(get_db)):
    return _map_goals(db)


@app.post("/goals", response_model=GoalMutationResponse, status_code=201)
def create_goal(payload: GoalCreate, db: Session = Depends(get_db)):
    user = get_user(db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    goal = Goal(
        title=payload.title.strip(),
        target_amount=round(payload.targetAmount, 2),
        saved_amount=round(payload.savedAmount, 2),
        eta_days=payload.etaDays,
        active=payload.active,
    )
    db.add(goal)

    delta = min(5.0, goal.target_amount / 60.0)
    _apply_score_delta(user, delta)
    db.add(user)

    db.commit()
    db.refresh(goal)
    db.refresh(user)

    return GoalMutationResponse(
        goal=_map_goal(goal),
        goals=_map_goals(db),
        score=_map_score(user),
        cards=_map_cards(db),
        warnings=[_map_warning(item) for item in db.query(Warning).order_by(Warning.id).all()],
        suggestions=[_map_suggestion(item) for item in db.query(Suggestion).order_by(Suggestion.id).all()],
        attentions=[_map_attention(item) for item in db.query(Attention).order_by(Attention.id).all()],
    )


@app.post("/goals/{goal_id}/saved_amount", response_model=GoalMutationResponse)
def update_goal_saved_amount(goal_id: int, payload: GoalUpdateSavedAmount, db: Session = Depends(get_db)):
    goal = db.query(Goal).filter(Goal.id == goal_id).one_or_none()
    if goal is None:
        raise HTTPException(status_code=404, detail=f"Goal '{goal_id}' not found")

    user = get_user(db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    previous_amount = goal.saved_amount
    goal.saved_amount = round(payload.savedAmount, 2)
    if payload.active is not None:
        goal.active = payload.active

    if goal.saved_amount >= goal.target_amount:
        goal.active = False

    delta_saved = goal.saved_amount - previous_amount
    if delta_saved != 0:
        reward = max(-5.0, min(5.0, delta_saved / 30.0))
        _apply_score_delta(user, reward)
        db.add(user)

    db.add(goal)
    db.commit()
    db.refresh(goal)
    db.refresh(user)

    return GoalMutationResponse(
        goal=_map_goal(goal),
        goals=_map_goals(db),
        score=_map_score(user),
        cards=_map_cards(db),
        warnings=[_map_warning(item) for item in db.query(Warning).order_by(Warning.id).all()],
        suggestions=[_map_suggestion(item) for item in db.query(Suggestion).order_by(Suggestion.id).all()],
        attentions=[_map_attention(item) for item in db.query(Attention).order_by(Attention.id).all()],
    )


@app.get("/challenges", response_model=List[ChallengeOut])
def challenges(db: Session = Depends(get_db)):
    return _map_challenges(db)


@app.get("/transactions", response_model=List[TransactionOut])
def transactions(db: Session = Depends(get_db)):
    txs = (
        db.query(Transaction)
        .order_by(Transaction.occurred_at.desc())
        .limit(200)
        .all()
    )
    return [_map_transaction(tx) for tx in txs]


@app.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db)):
    user = get_user(db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    cards_out = _map_cards(db)
    goals_out = [_map_goal(goal) for goal in db.query(Goal).order_by(Goal.id).all()]
    challenges_out = _map_challenges(db)
    warnings_out = [_map_warning(item) for item in db.query(Warning).order_by(Warning.id).all()]
    suggestions_out = [_map_suggestion(item) for item in db.query(Suggestion).order_by(Suggestion.id).all()]
    attentions_out = [_map_attention(item) for item in db.query(Attention).order_by(Attention.id).all()]
    transactions_out = [
        _map_transaction(tx)
        for tx in db.query(Transaction).order_by(Transaction.occurred_at.desc()).limit(200).all()
    ]
    return DashboardResponse(
        score=_map_score(user),
        cards=cards_out,
        goals=goals_out,
        challenges=challenges_out,
        warnings=warnings_out,
        suggestions=suggestions_out,
        attentions=attentions_out,
        transactions=transactions_out,
    )


@app.post("/transactions/debit", response_model=TransactionMutationResponse, status_code=201)
def create_debit_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    tx, user, _, _ = _create_transaction(db, payload, TransactionType.debit)
    db.commit()
    db.refresh(user)
    db.refresh(tx)
    cards = _map_cards(db)
    challenges = _map_challenges(db)
    return TransactionMutationResponse(
        transaction=_map_transaction(tx),
        score=_map_score(user),
        cards=cards,
        challenges=challenges,
    )


@app.post("/transactions/credit", response_model=TransactionMutationResponse, status_code=201)
def create_credit_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    tx, user, _, _ = _create_transaction(db, payload, TransactionType.credit)
    db.commit()
    db.refresh(user)
    db.refresh(tx)
    cards = _map_cards(db)
    challenges = _map_challenges(db)
    return TransactionMutationResponse(
        transaction=_map_transaction(tx),
        score=_map_score(user),
        cards=cards,
        challenges=challenges,
    )


@app.post("/challenges/{code}/trigger", response_model=ChallengeTriggerResponse)
def trigger_challenge(code: str, payload: ChallengeTriggerRequest, db: Session = Depends(get_db)):
    challenge = (
        db.query(Challenge)
        .filter(Challenge.code == code)
        .one_or_none()
    )
    if challenge is None:
        raise HTTPException(status_code=404, detail=f"Challenge '{code}' not found")

    challenge.day_progress += payload.progressIncrement
    challenge.streak_days += payload.progressIncrement
    if challenge.day_target and challenge.day_progress >= challenge.day_target:
        challenge.status = "completed"

    user = get_user(db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if challenge.type == ChallengeType.round_up:
        reward = max(2.0, challenge.points / 10.0)
        _apply_score_delta(user, reward)
        db.add(user)

    db.add(challenge)
    db.commit()
    db.refresh(user)
    db.refresh(challenge)
    return ChallengeTriggerResponse(
        challenge=_map_challenge(challenge),
        score=_map_score(user),
        challenges=_map_challenges(db),
    )


@app.post("/predict", response_model=List[PredictItem])
def predict(req: PredictRequest):
    model = _ensure_model()
    out: List[PredictItem] = []

    # Lightweight “why” extraction: re-run the same rule set to see if we hit
    def rule_why(t: str) -> Optional[str]:
        desc = normalize(t)
        for cat, patterns in RULES.items():
            for pat in patterns:
                if __import__("re").search(pat, desc):
                    return f"rule:{cat} ({pat})"
        return None

    for i, text in enumerate(req.texts):
        cat, conf, topk = predict_one(text, model, req.uncertain_threshold)
        why = rule_why(text)
        out.append(PredictItem(
            text=text,
            category=cat,
            confidence=round(float(conf), 3),
            top=[[c, round(float(p), 3)] for c, p in topk],
            rationale=why
        ))
    return out


class UpsertRule(BaseModel):
    pattern: str = Field(..., description="Substring or regex fragment to match (normalized)")
    category: str = Field(..., description="Target category")


@app.get("/rules")
def get_rules():
    return {"memory": _memory}


@app.post("/rules/upsert")
def upsert_rule(rule: UpsertRule):
    cat = rule.category
    if cat not in [
        "groceries","eating_out","utilities","transport","subscriptions",
        "shopping","health","entertainment","gambling","transfers_atm","other"
    ]:
        raise HTTPException(400, "Unknown category")
    key = normalize(rule.pattern)
    _memory[key] = cat
    _save_memory()
    return {"ok": True, "memory": _memory}


class TrainRow(BaseModel):
    text: str
    category: str


class TrainRequest(BaseModel):
    samples: List[TrainRow]


@app.post("/train")
def train_api(body: TrainRequest):
    """
    Demo-only: retrain the classifier with provided labeled samples.
    We append to the DEMO set to prevent catastrophic forgetting.
    """
    rows = DEMO.copy()
    for r in body.samples:
        rows.append(type(DEMO[0])(description=r.text, category=r.category))  # TxRow-like

    with _model_lock:
        model, _ = train_model(rows, verbose=False)
        save_model(model, MODEL_PATH)
        global _model
        _model = model

    return JSONResponse({"ok": True, "message": f"Trained with {len(rows)} rows"})
