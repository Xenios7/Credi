import enum
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Iterator, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    create_engine,
)
from sqlalchemy.orm import Session, declarative_base, relationship, sessionmaker

DATABASE_URL = "sqlite:///credi.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    future=True,
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False, future=True)

Base = declarative_base()


class ChallengeType(enum.Enum):
    generic = "generic"
    round_up = "round_up"


class TransactionType(enum.Enum):
    debit = "debit"
    credit = "credit"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    overall_score = Column(Float, default=700)
    monthly_score = Column(Float, default=70)
    trend = Column(String, default="flat")
    delta = Column(Float, default=0)
    streak_days = Column(Integer, default=0)
    last_score_update = Column(DateTime, default=datetime.utcnow)

    transactions = relationship("Transaction", back_populates="user")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    key = Column(String, unique=True, nullable=False)
    label = Column(String, nullable=False)
    icon = Column(String, nullable=True)

    card_metrics = relationship("CardCategoryMetric", back_populates="category")
    transactions = relationship("Transaction", back_populates="category")


class Card(Base):
    __tablename__ = "cards"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    last_month_total = Column(Float, default=0)
    this_month_total = Column(Float, default=0)

    transactions = relationship("Transaction", back_populates="card")
    category_metrics = relationship("CardCategoryMetric", back_populates="card")
    daily_metrics = relationship("DailyMetric", back_populates="card")


class CardCategoryMetric(Base):
    __tablename__ = "card_category_metrics"

    id = Column(Integer, primary_key=True)
    card_id = Column(String, ForeignKey("cards.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    total = Column(Float, default=0)
    budget_cap = Column(Float, nullable=True)

    card = relationship("Card", back_populates="category_metrics")
    category = relationship("Category", back_populates="card_metrics")


class DailyMetric(Base):
    __tablename__ = "daily_metrics"

    id = Column(Integer, primary_key=True)
    card_id = Column(String, ForeignKey("cards.id"), nullable=False)
    period = Column(String, nullable=False)  # last_month | this_month
    day = Column(Integer, nullable=False)
    amount = Column(Float, nullable=False)

    card = relationship("Card", back_populates="daily_metrics")


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    card_id = Column(String, ForeignKey("cards.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    amount = Column(Float, nullable=False)
    description = Column(String, nullable=False)
    type = Column(Enum(TransactionType), nullable=False)
    occurred_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="transactions")
    card = relationship("Card", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")


class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    target_amount = Column(Float, nullable=False)
    saved_amount = Column(Float, nullable=False)
    eta_days = Column(Integer, nullable=False)
    active = Column(Boolean, default=True)


class Challenge(Base):
    __tablename__ = "challenges"

    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    title = Column(String, nullable=False)
    points = Column(Integer, default=0)
    status = Column(String, default="active")
    day_progress = Column(Integer, default=0)
    day_target = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    type = Column(Enum(ChallengeType), default=ChallengeType.generic)


class Warning(Base):
    __tablename__ = "warnings"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    severity = Column(String, nullable=False)


class Suggestion(Base):
    __tablename__ = "suggestions"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    detail = Column(String, nullable=False)
    expected_impact = Column(String, nullable=True)


class Attention(Base):
    __tablename__ = "attentions"

    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    title = Column(String, nullable=False)
    detail = Column(String, nullable=False)
    risk = Column(String, nullable=False)


def create_database() -> None:
    Base.metadata.create_all(bind=engine)


@contextmanager
def session_scope() -> Iterator[Session]:
    session: Session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def _seed_daily_metrics(card: Card, period: str, base: float, variance: float) -> list[DailyMetric]:
    """Create deterministic daily metrics so graphs are reproducible."""
    points: list[DailyMetric] = []
    days = 30 if period == "last_month" else 15
    for day in range(1, days + 1):
        offset = ((day * 7) % 10) - 5  # deterministic pseudo-variance
        amount = max(0.0, base + (offset * variance / 10))
        points.append(DailyMetric(card=card, period=period, day=day, amount=round(amount, 2)))
    return points


def seed_data(force: bool = False) -> None:
    create_database()
    with session_scope() as session:
        if not force:
            user_exists = session.query(User).first()
            if user_exists:
                return

        session.query(DailyMetric).delete()
        session.query(CardCategoryMetric).delete()
        session.query(Transaction).delete()
        session.query(Challenge).delete()
        session.query(Goal).delete()
        session.query(Attention).delete()
        session.query(Suggestion).delete()
        session.query(Warning).delete()
        session.query(Card).delete()
        session.query(Category).delete()
        session.query(User).delete()

        user = User(
            name="Demo User",
            overall_score=742,
            monthly_score=78,
            trend="up",
            delta=6,
            streak_days=12,
        )
        session.add(user)

        categories = [
            Category(key="groceries", label="Groceries", icon="ShoppingCart"),
            Category(key="eating_out", label="Eating Out", icon="UtensilsCrossed"),
            Category(key="utilities", label="Utilities", icon="Zap"),
            Category(key="transport", label="Transport", icon="Car"),
            Category(key="subscriptions", label="Subscriptions", icon="Repeat"),
            Category(key="shopping", label="Shopping", icon="ShoppingBag"),
            Category(key="health", label="Health", icon="HeartPulse"),
            Category(key="entertainment", label="Entertainment", icon="PartyPopper"),
            Category(key="gambling", label="Gambling", icon="Dices"),
            Category(key="transfers_atm", label="Transfers & ATM", icon="Wallet"),
            Category(key="other", label="Other", icon="Circle"),
            Category(key="travel", label="Travel", icon="Plane"),
            Category(key="insurance", label="Insurance", icon="Shield"),
            Category(key="education", label="Education", icon="GraduationCap"),
        ]
        session.add_all(categories)
        session.flush()
        category_lookup = {c.key: c for c in categories}

        cards = [
            Card(id="boc", name="Bank of Cyprus", last_month_total=1842, this_month_total=1456),
            Card(id="revolut", name="Revolut", last_month_total=986, this_month_total=743),
            Card(id="amex", name="American Express Platinum", last_month_total=1324, this_month_total=982),
        ]
        session.add_all(cards)
        session.flush()
        card_lookup = {card.id: card for card in cards}

        card_metrics = [
            # Bank of Cyprus
            CardCategoryMetric(card_id="boc", category_id=category_lookup["groceries"].id, total=342, budget_cap=400),
            CardCategoryMetric(card_id="boc", category_id=category_lookup["eating_out"].id, total=156, budget_cap=150),
            CardCategoryMetric(card_id="boc", category_id=category_lookup["utilities"].id, total=198, budget_cap=200),
            CardCategoryMetric(card_id="boc", category_id=category_lookup["transport"].id, total=89, budget_cap=120),
            CardCategoryMetric(card_id="boc", category_id=category_lookup["subscriptions"].id, total=67, budget_cap=80),
            CardCategoryMetric(card_id="boc", category_id=category_lookup["shopping"].id, total=604, budget_cap=500),
            CardCategoryMetric(card_id="boc", category_id=category_lookup["gambling"].id, total=125, budget_cap=None),
            CardCategoryMetric(card_id="boc", category_id=category_lookup["entertainment"].id, total=145, budget_cap=100),
            # Revolut
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["groceries"].id, total=128, budget_cap=200),
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["eating_out"].id, total=234, budget_cap=180),
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["utilities"].id, total=45, budget_cap=100),
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["transport"].id, total=156, budget_cap=150),
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["subscriptions"].id, total=89, budget_cap=100),
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["shopping"].id, total=91, budget_cap=150),
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["gambling"].id, total=85, budget_cap=None),
            CardCategoryMetric(card_id="revolut", category_id=category_lookup["entertainment"].id, total=120, budget_cap=100),
            # American Express
            CardCategoryMetric(card_id="amex", category_id=category_lookup["travel"].id, total=420, budget_cap=500),
            CardCategoryMetric(card_id="amex", category_id=category_lookup["shopping"].id, total=260, budget_cap=400),
            CardCategoryMetric(card_id="amex", category_id=category_lookup["insurance"].id, total=180, budget_cap=220),
            CardCategoryMetric(card_id="amex", category_id=category_lookup["education"].id, total=120, budget_cap=150),
            CardCategoryMetric(card_id="amex", category_id=category_lookup["entertainment"].id, total=75, budget_cap=150),
        ]
        session.add_all(card_metrics)

        daily_metric_profiles = {
            "boc": (60, 40, 48, 35),
            "revolut": (33, 25, 49, 30),
            "amex": (45, 32, 38, 24),
        }
        for card in cards:
            last_base, last_variance, this_base, this_variance = daily_metric_profiles.get(
                card.id, (35, 20, 30, 15)
            )
            last_month_points = _seed_daily_metrics(card, "last_month", base=last_base, variance=last_variance)
            this_month_points = _seed_daily_metrics(card, "this_month", base=this_base, variance=this_variance)
            session.add_all(last_month_points + this_month_points)

        base_date = datetime.utcnow()
        transactions = [
            Transaction(
                user=user,
                card=card_lookup["boc"],
                category=category_lookup["groceries"],
                amount=54.30,
                description="Alpha Mega groceries",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=1),
            ),
            Transaction(
                user=user,
                card=card_lookup["boc"],
                category=category_lookup["gambling"],
                amount=30.00,
                description="Online gaming top-up",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=2),
            ),
            Transaction(
                user=user,
                card=card_lookup["boc"],
                category=category_lookup["utilities"],
                amount=92.15,
                description="Electricity bill payment",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=4),
            ),
            Transaction(
                user=user,
                card=card_lookup["revolut"],
                category=category_lookup["eating_out"],
                amount=22.5,
                description="Lunch at Momo",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=3),
            ),
            Transaction(
                user=user,
                card=card_lookup["revolut"],
                category=category_lookup["transfers_atm"],
                amount=80.0,
                description="Salary top-up",
                type=TransactionType.credit,
                occurred_at=base_date - timedelta(days=5),
            ),
            Transaction(
                user=user,
                card=card_lookup["revolut"],
                category=category_lookup["subscriptions"],
                amount=12.99,
                description="Spotify subscription",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=6),
            ),
            Transaction(
                user=user,
                card=card_lookup["revolut"],
                category=category_lookup["transport"],
                amount=18.40,
                description="Weekly bus pass",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=7),
            ),
            Transaction(
                user=user,
                card=card_lookup["amex"],
                category=category_lookup["travel"],
                amount=210.00,
                description="Weekend getaway flights",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=8),
            ),
            Transaction(
                user=user,
                card=card_lookup["amex"],
                category=category_lookup["insurance"],
                amount=92.00,
                description="Annual travel insurance premium",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=12),
            ),
            Transaction(
                user=user,
                card=card_lookup["amex"],
                category=category_lookup["education"],
                amount=59.00,
                description="Online budgeting course",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=10),
            ),
            Transaction(
                user=user,
                card=card_lookup["amex"],
                category=category_lookup["shopping"],
                amount=145.75,
                description="Home essentials purchase",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=9),
            ),
            Transaction(
                user=user,
                card=card_lookup["amex"],
                category=category_lookup["entertainment"],
                amount=34.99,
                description="Concert ticket pre-sale",
                type=TransactionType.debit,
                occurred_at=base_date - timedelta(days=11),
            ),
        ]
        session.add_all(transactions)

        goals = [
            Goal(title="Emergency Fund", target_amount=300, saved_amount=90, eta_days=45, active=True),
            Goal(title="Utilities Buffer", target_amount=100, saved_amount=20, eta_days=60, active=True),
            Goal(title="Vacation Fund", target_amount=1200, saved_amount=320, eta_days=90, active=True),
            Goal(title="Credit Card Paydown", target_amount=600, saved_amount=180, eta_days=75, active=True),
            Goal(title="Home Deposit Booster", target_amount=5000, saved_amount=1250, eta_days=300, active=False),
        ]
        session.add_all(goals)

        challenges = [
            Challenge(
                code="no_eating_out",
                title="No Eating Out for 7 Days",
                points=50,
                status="active",
                day_progress=3,
                day_target=7,
                streak_days=3,
                type=ChallengeType.generic,
            ),
            Challenge(
                code="groceries_cap",
                title="Cap Groceries < €50/week",
                points=40,
                status="active",
                day_progress=2,
                day_target=7,
                streak_days=2,
                type=ChallengeType.generic,
            ),
            Challenge(
                code="round_up",
                title="Enable €5 Round-ups",
                points=30,
                status="active",
                day_progress=1,
                day_target=5,
                streak_days=1,
                type=ChallengeType.round_up,
            ),
            Challenge(
                code="daily_saver",
                title="Save €10 Every Day",
                points=60,
                status="active",
                day_progress=4,
                day_target=10,
                streak_days=4,
                type=ChallengeType.round_up,
            ),
            Challenge(
                code="no_gambling_weekend",
                title="No Gambling This Weekend",
                points=35,
                status="active",
                day_progress=1,
                day_target=2,
                streak_days=1,
                type=ChallengeType.generic,
            ),
            Challenge(
                code="insurance_review",
                title="Review Insurance Policies",
                points=20,
                status="completed",
                day_progress=5,
                day_target=5,
                streak_days=5,
                type=ChallengeType.generic,
            ),
        ]
        session.add_all(challenges)

        warnings = [
            Warning(
                title="High Credit Utilization",
                description="Your current utilization is at 42%. Keeping it below 30% can improve your score.",
                severity="medium",
            ),
            Warning(
                title="Irregular Savings Pattern",
                description="Your savings streak was broken last week. Resume with small, consistent amounts.",
                severity="low",
            ),
            Warning(
                title="Payment Due Soon",
                description="Your American Express statement is due in 5 days. Pay to avoid a late fee.",
                severity="high",
            ),
            Warning(
                title="Travel Spending Spike",
                description="Travel spending is up 35% compared to last month. Review your budget caps.",
                severity="medium",
            ),
        ]
        session.add_all(warnings)

        suggestions = [
            Suggestion(
                title="Enable €5 round-ups",
                detail="Build your savings streak automatically with every purchase.",
                expected_impact="+6 pts in ~30 days",
            ),
            Suggestion(
                title="Pay €25 toward card balance",
                detail="Dropping utilization below 30% can boost your score quickly.",
                expected_impact="+8 pts in ~7 days",
            ),
            Suggestion(
                title="Lock Eating Out at €80 this month",
                detail="Reduce discretionary spending to avoid month-end squeeze.",
                expected_impact="+4 pts in ~14 days",
            ),
            Suggestion(
                title="Top-up €3 today",
                detail="Keep your savings streak alive with small, consistent amounts.",
                expected_impact="+2 pts in ~3 days",
            ),
            Suggestion(
                title="Move bill date after payday",
                detail="Avoid late payment markers and improve stability.",
                expected_impact="+5 pts in ~30 days",
            ),
            Suggestion(
                title="Schedule AMEX autopay",
                detail="Turn on full balance autopay to stay current effortlessly.",
                expected_impact="+7 pts in ~30 days",
            ),
            Suggestion(
                title="Review monthly subscriptions",
                detail="Cancel unused services to free up €20 per month.",
                expected_impact="+3 pts in ~14 days",
            ),
            Suggestion(
                title="Boost emergency fund by €50",
                detail="Top up your emergency fund before month end.",
                expected_impact="+5 pts in ~10 days",
            ),
        ]
        session.add_all(suggestions)

        attentions = [
            Attention(
                code="att_gambling",
                title="Watch out! You have spent a lot in Gambling!",
                detail="High risk spending that negatively impacts your credit score.",
                risk="high",
            ),
            Attention(
                code="att_subscriptions",
                title="Your subscriptions increased this month",
                detail="Consider canceling unused ones to save money.",
                risk="medium",
            ),
            Attention(
                code="att_savings",
                title="Irregular savings pattern",
                detail="Your streak was broken. Resume with small, consistent amounts.",
                risk="low",
            ),
            Attention(
                code="att_cashflow",
                title="Cash-flow dip near month-end",
                detail="Avoid over-saving; consider auto-pause if balance runs low.",
                risk="medium",
            ),
            Attention(
                code="att_discretionary",
                title="Discretionary spike this week",
                detail="Cap spending categories to avoid end-of-month pressure.",
                risk="low",
            ),
            Attention(
                code="att_travel",
                title="Travel budget trending high",
                detail="Travel spending is 35% above your monthly pacing.",
                risk="medium",
            ),
            Attention(
                code="att_autopay",
                title="AMEX autopay is not enabled",
                detail="Set up autopay to avoid missed or late payments.",
                risk="high",
            ),
            Attention(
                code="att_education",
                title="Track education ROI",
                detail="Review whether new courses deliver value for money.",
                risk="low",
            ),
        ]
        session.add_all(attentions)


def get_user(session, user_id: int = 1) -> Optional[User]:
    return session.get(User, user_id)
