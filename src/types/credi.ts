export type ScoreTrend = "up" | "down" | "flat";

export interface Score {
  overall: number;       // 0..1000
  monthly: number;       // 0..100
  trend: ScoreTrend;     // month-over-month for monthly score
  delta: number;         // signed delta for monthly
}

export interface WarningItem {
  id: string;
  title: string;
  description: string;
  severity: "low" | "medium" | "high";
}

export interface CardAccount {
  id: string;            // "boc" | "revolut"
  name: string;          // "BoC" | "Revolut"
  lastMonthTotal: number;
  thisMonthTotal: number;
  dailySeriesLastMonth: { day: number; amount: number }[];
  dailySeriesThisMonth: { day: number; amount: number }[];
  categories: Array<{ 
    key: string; 
    label: string; 
    icon: string; 
    total: number; 
    budgetCap?: number;
  }>;
}

export interface Goal {
  id: string;
  title: string;
  targetAmount: number;
  savedAmount: number;
  etaDays: number;
  active: boolean;
}

export interface Challenge {
  id: string;
  code?: string;
  title: string;
  points: number;
  status: "active" | "completed";
  dayProgress: number;   // e.g., 3 of 7
  dayTarget: number;
  streakDays: number;
}

export interface Suggestion {
  id: string;
  title: string;
  detail: string;
  expectedImpact?: string; // "+6 pts in ~30d"
}

export interface Attention {
  id: string;
  code?: string;
  title: string;
  detail: string;
  risk: "low" | "medium" | "high";
}
