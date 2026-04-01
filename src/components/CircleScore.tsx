import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';
import type { ScoreTrend } from '@/types/credi';

interface CircleScoreProps {
  label: string;
  value: number;
  maxValue: number;
  trend?: ScoreTrend;
  delta?: number;
  onClick?: () => void;
}

export const CircleScore = ({ label, value, maxValue, trend, delta, onClick }: CircleScoreProps) => {
  const percentage = (value / maxValue) * 100;
  const circumference = 2 * Math.PI * 45;
  const strokeDashoffset = circumference - (percentage / 100) * circumference;

  const getTrendIcon = () => {
    if (!trend || trend === "flat") return <Minus className="h-3 w-3" />;
    return trend === "up" ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />;
  };

  const getTrendColor = () => {
    if (!trend || trend === "flat") return "bg-muted text-muted-foreground";
    return trend === "up" ? "bg-success/10 text-success" : "bg-destructive/10 text-destructive";
  };

  return (
    <motion.div
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
      onClick={onClick}
      className="bg-card p-6 rounded-2xl shadow-sm cursor-pointer"
    >
      <p className="text-sm text-muted-foreground mb-4">{label}</p>
      
      <div className="relative w-32 h-32 mx-auto mb-4">
        {/* Glow effect */}
        <div className="absolute inset-0 bg-primary/20 rounded-full blur-xl opacity-50" />
        
        <svg className="w-full h-full -rotate-90 relative">
          <defs>
            <linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="hsl(var(--primary))" />
              <stop offset="100%" stopColor="hsl(var(--accent))" />
            </linearGradient>
          </defs>
          <circle
            cx="64"
            cy="64"
            r="45"
            stroke="currentColor"
            strokeWidth="8"
            fill="none"
            className="text-muted"
          />
          <motion.circle
            cx="64"
            cy="64"
            r="45"
            stroke="url(#scoreGradient)"
            strokeWidth="8"
            fill="none"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1, ease: "easeOut" }}
          />
        </svg>
        
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center">
            <motion.p
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.5, type: "spring" }}
              className="text-3xl font-bold text-foreground"
            >
              {value}
            </motion.p>
          </div>
        </div>
      </div>

      {trend && delta !== undefined && (
        <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${getTrendColor()}`}>
          {getTrendIcon()}
          <span>{delta > 0 ? '+' : ''}{delta} pts</span>
        </div>
      )}
    </motion.div>
  );
};
