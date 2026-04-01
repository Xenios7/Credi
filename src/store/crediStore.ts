import { create } from "zustand";
import { apiFetch } from "@/lib/api";
import type {
  Attention,
  CardAccount,
  Challenge,
  Goal,
  Score,
  ScoreTrend,
  Suggestion,
  WarningItem,
} from "@/types/credi";

const DEFAULT_SCORE: Score = {
  overall: 0,
  monthly: 0,
  trend: "flat",
  delta: 0,
};

type TransactionKind = "debit" | "credit";

export interface TransactionPayload {
  amount: number;
  cardId: string;
  categoryKey: string;
  description?: string;
}

export interface ChallengeTriggerPayload {
  progressIncrement?: number;
}

interface ApiScore {
  overall: number;
  monthly: number;
  trend: ScoreTrend;
  delta: number;
  streakDays: number;
}

interface ApiCardCategory {
  key: string;
  label: string;
  icon?: string | null;
  total: number;
  budgetCap?: number | null;
}

interface ApiCard {
  id: string;
  name: string;
  lastMonthTotal: number;
  thisMonthTotal: number;
  dailySeriesLastMonth: { day: number; amount: number }[];
  dailySeriesThisMonth: { day: number; amount: number }[];
  categories: ApiCardCategory[];
}

interface ApiGoal {
  id: number;
  title: string;
  targetAmount: number;
  savedAmount: number;
  etaDays: number;
  active: boolean;
}

interface ApiChallenge {
  id: number;
  code: string;
  title: string;
  points: number;
  status: "active" | "completed";
  dayProgress: number;
  dayTarget: number;
  streakDays: number;
}

interface ApiWarning {
  id: number;
  title: string;
  description: string;
  severity: string;
}

interface ApiSuggestion {
  id: number;
  title: string;
  detail: string;
  expectedImpact?: string | null;
}

interface ApiAttention {
  id: number;
  code: string;
  title: string;
  detail: string;
  risk: string;
}

interface DashboardResponse {
  score: ApiScore;
  cards: ApiCard[];
  goals: ApiGoal[];
  challenges: ApiChallenge[];
  warnings: ApiWarning[];
  suggestions: ApiSuggestion[];
  attentions: ApiAttention[];
  transactions: unknown[];
}

interface TransactionMutationResponse {
  transaction: unknown;
  score: ApiScore;
  cards: ApiCard[];
  challenges: ApiChallenge[];
}

interface ChallengeTriggerResponse {
  challenge: ApiChallenge;
  score: ApiScore;
  challenges: ApiChallenge[];
}

interface GoalMutationResponse {
  goal: ApiGoal;
  goals: ApiGoal[];
  score: ApiScore;
  cards: ApiCard[];
  warnings: ApiWarning[];
  suggestions: ApiSuggestion[];
  attentions: ApiAttention[];
}

interface GoalCreatePayload {
  title: string;
  targetAmount: number;
  savedAmount?: number;
  etaDays?: number;
  active?: boolean;
}

const mapScore = (score: ApiScore): Score => ({
  overall: score.overall,
  monthly: score.monthly,
  trend: score.trend,
  delta: score.delta,
});

const mapCard = (card: ApiCard): CardAccount => ({
  id: card.id,
  name: card.name,
  lastMonthTotal: card.lastMonthTotal,
  thisMonthTotal: card.thisMonthTotal,
  dailySeriesLastMonth: card.dailySeriesLastMonth.map((point) => ({
    day: point.day,
    amount: point.amount,
  })),
  dailySeriesThisMonth: card.dailySeriesThisMonth.map((point) => ({
    day: point.day,
    amount: point.amount,
  })),
  categories: card.categories.map((category) => ({
    key: category.key,
    label: category.label,
    icon: category.icon ?? "Circle",
    total: category.total,
    budgetCap: category.budgetCap ?? undefined,
  })),
});

const mapGoal = (goal: ApiGoal): Goal => ({
  id: String(goal.id),
  title: goal.title,
  targetAmount: goal.targetAmount,
  savedAmount: goal.savedAmount,
  etaDays: goal.etaDays,
  active: goal.active,
});

const mapChallenge = (challenge: ApiChallenge): Challenge => ({
  id: String(challenge.id),
  code: challenge.code,
  title: challenge.title,
  points: challenge.points,
  status: challenge.status,
  dayProgress: challenge.dayProgress,
  dayTarget: challenge.dayTarget,
  streakDays: challenge.streakDays,
});

const mapWarning = (warning: ApiWarning): WarningItem => ({
  id: String(warning.id),
  title: warning.title,
  description: warning.description,
  severity: warning.severity as WarningItem["severity"],
});

const mapSuggestion = (suggestion: ApiSuggestion): Suggestion => ({
  id: String(suggestion.id),
  title: suggestion.title,
  detail: suggestion.detail,
  expectedImpact: suggestion.expectedImpact ?? undefined,
});

const mapAttention = (attention: ApiAttention): Attention => ({
  id: String(attention.id),
  code: attention.code,
  title: attention.title,
  detail: attention.detail,
  risk: attention.risk as Attention["risk"],
});

interface CrediState {
  score: Score;
  warnings: WarningItem[];
  cards: CardAccount[];
  selectedCardId: string;
  goals: Goal[];
  challenges: Challenge[];
  suggestions: Suggestion[];
  attentions: Attention[];
  streakDays: number;
  loading: boolean;
  isSyncing: boolean;
  error?: string;
  backendHydrated: boolean;
  setSelectedCard: (id: string) => void;
  createGoal: (payload: GoalCreatePayload) => Promise<void>;
  updateGoalSavedAmount: (goalId: string, savedAmount: number) => Promise<void>;
  activateGoal: (suggestionId: string) => Promise<void>;
  activateChallenge: (attentionId: string) => void;
  loadDashboard: () => Promise<void>;
  createTransaction: (type: TransactionKind, payload: TransactionPayload) => Promise<void>;
  triggerChallengeProgress: (code: string, payload?: ChallengeTriggerPayload) => Promise<void>;
}

export const useCrediStore = create<CrediState>((set, get) => {
  const loadDashboard = async () => {
    const state = get();
    if (state.loading || state.isSyncing) {
      return;
    }

    set({ loading: true, error: undefined });
    try {
      const data = await apiFetch<DashboardResponse>("/dashboard");
      set((prev) => {
        const cards = data.cards.map(mapCard);
        const selectedCardId =
          prev.selectedCardId && cards.some((card) => card.id === prev.selectedCardId)
            ? prev.selectedCardId
            : cards[0]?.id ?? "";

        return {
          score: mapScore(data.score),
          streakDays: data.score.streakDays,
          cards,
          goals: data.goals.map(mapGoal),
          challenges: data.challenges.map(mapChallenge),
          warnings: data.warnings.map(mapWarning),
          suggestions: data.suggestions.map(mapSuggestion),
          attentions: data.attentions.map(mapAttention),
          selectedCardId,
          loading: false,
          error: undefined,
          backendHydrated: true,
        };
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unable to load dashboard data";
      console.error("[CrediStore] loadDashboard failed", error);
      set({ loading: false, error: message });
      throw error;
    }
  };

  const createGoal = async (payload: GoalCreatePayload) => {
    set({ isSyncing: true, error: undefined });
    try {
      const body = {
        title: payload.title,
        targetAmount: payload.targetAmount,
        savedAmount: payload.savedAmount ?? 0,
        etaDays: payload.etaDays ?? 30,
        active: payload.active ?? true,
      };
      const data = await apiFetch<GoalMutationResponse>("/goals", {
        method: "POST",
        body,
      });
      set((prev) => {
        const cards = data.cards.map(mapCard);
        const selectedCardId =
          prev.selectedCardId && cards.some((card) => card.id === prev.selectedCardId)
            ? prev.selectedCardId
            : cards[0]?.id ?? "";

        return {
          score: mapScore(data.score),
          streakDays: data.score.streakDays,
          cards,
          goals: data.goals.map(mapGoal),
          warnings: data.warnings.map(mapWarning),
          suggestions: data.suggestions.map(mapSuggestion),
          attentions: data.attentions.map(mapAttention),
          selectedCardId,
          isSyncing: false,
          error: undefined,
          backendHydrated: true,
        };
      });
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Unable to create goal";
      console.error("[CrediStore] createGoal failed", error);
      set({ isSyncing: false, error: message });
      throw error;
    }
  };

  const updateGoalSavedAmount = async (goalId: string, savedAmount: number) => {
    set({ isSyncing: true, error: undefined });
    try {
      const goalIdentifier = goalId.trim();
      if (!goalIdentifier) {
        throw new Error("Goal id is required");
      }
      const data = await apiFetch<GoalMutationResponse>(`/goals/${goalIdentifier}/saved_amount`, {
        method: "POST",
        body: { savedAmount },
      });
      set((prev) => {
        const cards = data.cards.map(mapCard);
        const selectedCardId =
          prev.selectedCardId && cards.some((card) => card.id === prev.selectedCardId)
            ? prev.selectedCardId
            : cards[0]?.id ?? "";

        return {
          score: mapScore(data.score),
          streakDays: data.score.streakDays,
          cards,
          goals: data.goals.map(mapGoal),
          warnings: data.warnings.map(mapWarning),
          suggestions: data.suggestions.map(mapSuggestion),
          attentions: data.attentions.map(mapAttention),
          selectedCardId,
          isSyncing: false,
          error: undefined,
          backendHydrated: true,
        };
      });
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Unable to update goal progress";
      console.error("[CrediStore] updateGoalSavedAmount failed", error);
      set({ isSyncing: false, error: message });
      throw error;
    }
  };

  const createTransaction = async (type: TransactionKind, payload: TransactionPayload) => {
    set({ isSyncing: true, error: undefined });
    try {
      const data = await apiFetch<TransactionMutationResponse>(`/transactions/${type}`, {
        method: "POST",
        body: payload,
      });
      set((prev) => {
        const cards = data.cards.map(mapCard);
        const selectedCardId =
          prev.selectedCardId && cards.some((card) => card.id === prev.selectedCardId)
            ? prev.selectedCardId
            : cards[0]?.id ?? "";

        return {
          score: mapScore(data.score),
          streakDays: data.score.streakDays,
          cards,
          challenges: data.challenges.map(mapChallenge),
          selectedCardId,
          isSyncing: false,
          error: undefined,
          backendHydrated: true,
        };
      });
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Unable to process transaction request";
      console.error("[CrediStore] createTransaction failed", error);
      set({ isSyncing: false, error: message });
      throw error;
    }
  };

  const triggerChallengeProgress = async (
    code: string,
    payload: ChallengeTriggerPayload = { progressIncrement: 1 },
  ) => {
    set({ isSyncing: true, error: undefined });
    try {
      const data = await apiFetch<ChallengeTriggerResponse>(`/challenges/${code}/trigger`, {
        method: "POST",
        body: payload,
      });
      set({
        score: mapScore(data.score),
        streakDays: data.score.streakDays,
        challenges: data.challenges.map(mapChallenge),
        isSyncing: false,
        error: undefined,
        backendHydrated: true,
      });
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Unable to update challenge progress";
      console.error("[CrediStore] triggerChallengeProgress failed", error);
      set({ isSyncing: false, error: message });
      throw error;
    }
  };

  const initialState: CrediState = {
    score: DEFAULT_SCORE,
    warnings: [],
    cards: [],
    selectedCardId: "",
    goals: [],
    challenges: [],
    suggestions: [],
    attentions: [],
    streakDays: 0,
    loading: false,
    isSyncing: false,
    error: undefined,
    backendHydrated: false,
    setSelectedCard: (id) =>
      set((state) => ({
        selectedCardId: state.cards.some((card) => card.id === id) ? id : state.selectedCardId,
      })),
    createGoal,
    updateGoalSavedAmount,
    activateGoal: async (suggestionId) => {
      const state = get();
      const suggestion = state.suggestions.find((item) => item.id === suggestionId);
      if (!suggestion) {
        return;
      }
      await state.createGoal({
        title: suggestion.title,
        targetAmount: 100,
        savedAmount: 0,
        etaDays: 30,
        active: true,
      });
    },
    activateChallenge: (attentionId) =>
      set((state) => {
        const attention = state.attentions.find((item) => item.id === attentionId);
        if (!attention) {
          return state;
        }
        const newChallenge: Challenge = {
          id: `ch${Date.now()}`,
          code: attention.code ?? attention.id,
          title: attention.title,
          points: 40,
          status: "active",
          dayProgress: 0,
          dayTarget: 7,
          streakDays: 0,
        };
        return {
          challenges: [...state.challenges, newChallenge],
        };
      }),
    loadDashboard,
    createTransaction,
    triggerChallengeProgress,
  };

  loadDashboard().catch(() => {
    // Errors handled within loadDashboard
  });

  return initialState;
});
