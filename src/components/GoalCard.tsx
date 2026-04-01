import { motion } from 'framer-motion';
import { Clock } from 'lucide-react';
import { Button } from './ui/button';

interface GoalCardProps {
  id: string;
  title: string;
  targetAmount: number;
  savedAmount: number;
  etaDays: number;
  onEdit?: () => void;
}

export const GoalCard = ({ id, title, targetAmount, savedAmount, etaDays, onEdit }: GoalCardProps) => {
  const safeTarget = targetAmount > 0 ? targetAmount : 1;
  const rawPercentage = (savedAmount / safeTarget) * 100;
  const percentage = Math.max(0, Math.min(100, rawPercentage));
  const circumference = 2 * Math.PI * 32;
  const strokeDashoffset = circumference - (percentage / 100) * circumference;
  const gradientId = `goalGradient-${id}`.replace(/[^a-zA-Z0-9_-]/g, "-");

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      whileHover={{ scale: 1.02 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
      className="bg-card p-6 rounded-3xl shadow-sm border border-border hover:shadow-lg hover:shadow-accent/20 transition-all"
    >
      <div className="flex items-start gap-4">
        <div className="relative w-20 h-20 flex-shrink-0">
          <svg className="w-full h-full -rotate-90">
            <defs>
              <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="hsl(var(--success))" />
                <stop offset="100%" stopColor="hsl(var(--accent))" />
              </linearGradient>
            </defs>
            <circle
              cx="40"
              cy="40"
              r="32"
              stroke="currentColor"
              strokeWidth="6"
              fill="none"
              className="text-muted"
            />
            <motion.circle
              cx="40"
              cy="40"
              r="32"
              stroke={`url(#${gradientId})`}
              strokeWidth="6"
              fill="none"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
              initial={{ strokeDashoffset: circumference }}
              animate={{ strokeDashoffset }}
              transition={{ duration: 1, ease: "easeOut" }}
              style={{
                filter: 'drop-shadow(0 0 8px hsl(var(--accent) / 0.4))',
              }}
            />
          </svg>
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="text-sm font-bold text-foreground">{percentage.toFixed(0)}%</span>
          </div>
        </div>

        <div className="flex-1">
          <h3 className="font-semibold text-foreground mb-1">{title}</h3>
          <p className="text-sm text-muted-foreground mb-2">
            €{savedAmount} of €{targetAmount}
          </p>
          <div className="flex items-center gap-1 text-xs text-muted-foreground">
            <Clock className="h-3 w-3" />
            <span>~{etaDays} days to goal</span>
          </div>
        </div>

        {onEdit && (
          <Button variant="ghost" size="sm" onClick={onEdit}>
            Edit
          </Button>
        )}
      </div>
    </motion.div>
  );
};
