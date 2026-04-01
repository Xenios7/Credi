import { motion } from 'framer-motion';
import { Flame, Trophy } from 'lucide-react';

interface ChallengeCardProps {
  title: string;
  points: number;
  dayProgress: number;
  dayTarget: number;
  streakDays: number;
}

export const ChallengeCard = ({ title, points, dayProgress, dayTarget, streakDays }: ChallengeCardProps) => {
  const percentage = (dayProgress / dayTarget) * 100;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      whileHover={{ scale: 1.02 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
      className="bg-card p-5 rounded-2xl shadow-sm border border-border hover:shadow-lg hover:shadow-primary/10 transition-all"
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <h3 className="font-semibold text-foreground mb-1">{title}</h3>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1 px-2.5 py-1 bg-gradient-to-r from-warning/20 to-warning/10 text-warning rounded-full text-xs font-medium shadow-sm">
              <Trophy className="h-3.5 w-3.5" />
              <span>{points} pts</span>
            </div>
            {streakDays > 0 && (
              <div className="flex items-center gap-1 px-2.5 py-1 bg-gradient-to-r from-accent/20 to-accent/10 text-accent rounded-full text-xs font-medium shadow-sm">
                <Flame className="h-3.5 w-3.5" />
                <span>{streakDays} day{streakDays !== 1 ? 's' : ''}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      <div>
        <div className="flex justify-between text-xs text-muted-foreground mb-2">
          <span>Day {dayProgress} of {dayTarget}</span>
          <span className="font-semibold">{percentage.toFixed(0)}%</span>
        </div>
        <div className="h-2.5 bg-muted rounded-full overflow-hidden shadow-inner">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${percentage}%` }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            className="h-full bg-gradient-to-r from-primary to-accent shadow-sm"
            style={{
              boxShadow: '0 0 10px hsl(var(--accent) / 0.5)',
            }}
          />
        </div>
      </div>
    </motion.div>
  );
};
