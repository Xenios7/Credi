import { useEffect } from 'react';
import { GoalCard } from '@/components/GoalCard';
import { ChallengeCard } from '@/components/ChallengeCard';
import { useCrediStore } from '@/store/crediStore';
import { motion } from 'framer-motion';

export default function Goals() {
  const { goals, challenges, backendHydrated, loading, error, loadDashboard } = useCrediStore();

  useEffect(() => {
    if (!backendHydrated && !loading) {
      loadDashboard().catch(() => {
        /* error handled in store */
      });
    }
  }, [backendHydrated, loading, loadDashboard]);

  if (loading && !backendHydrated) {
    return (
      <div className="pb-20 px-4 pt-8 max-w-2xl mx-auto">
        <p className="text-muted-foreground">Loading goals…</p>
      </div>
    );
  }

  if (error && !backendHydrated) {
    return (
      <div className="pb-20 px-4 pt-8 max-w-2xl mx-auto">
        <p className="text-destructive">Unable to load goals: {error}</p>
      </div>
    );
  }

  return (
    <div className="pb-20 px-4 pt-8 max-w-2xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <h1 className="text-4xl font-bold text-foreground mb-3">Goals & Challenges</h1>
        <p className="text-muted-foreground text-lg">Track your progress and earn points</p>
      </motion.div>

      {/* Active Goals */}
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="mb-10 p-6 rounded-3xl bg-gradient-to-br from-success/5 via-accent/5 to-primary/5"
      >
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-2xl font-bold text-foreground">Active Goals</h2>
          {goals.length > 0 && (
            <div className="px-3 py-1.5 bg-gradient-to-r from-success/20 to-accent/20 text-accent rounded-full text-sm font-bold shadow-sm">
              {goals.length}
            </div>
          )}
        </div>
        {goals.length > 0 ? (
          <div className="space-y-4">
            {goals.map((goal, index) => (
              <motion.div
                key={goal.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 + index * 0.1 }}
              >
                <GoalCard {...goal} />
              </motion.div>
            ))}
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.2 }}
            className="bg-card border-2 border-dashed border-border p-10 rounded-3xl text-center"
          >
            <div className="max-w-xs mx-auto">
              <p className="text-muted-foreground font-medium text-lg">No active goals yet</p>
              <p className="text-sm text-muted-foreground mt-2">
                Visit Coach to activate suggestions and start tracking your progress
              </p>
            </div>
          </motion.div>
        )}
      </motion.div>

      {/* Active Challenges */}
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="mb-4 p-6 rounded-3xl bg-gradient-to-br from-primary/5 via-warning/5 to-accent/5"
      >
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-2xl font-bold text-foreground">Active Challenges</h2>
          {challenges.length > 0 && (
            <div className="px-3 py-1.5 bg-gradient-to-r from-primary/20 to-warning/20 text-primary rounded-full text-sm font-bold shadow-sm">
              {challenges.length}
            </div>
          )}
        </div>
        {challenges.length > 0 ? (
          <div className="space-y-4">
            {challenges.map((challenge, index) => (
              <motion.div
                key={challenge.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 + index * 0.1 }}
              >
                <ChallengeCard {...challenge} />
              </motion.div>
            ))}
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
            className="bg-card border-2 border-dashed border-border p-10 rounded-3xl text-center"
          >
            <div className="max-w-xs mx-auto">
              <p className="text-muted-foreground font-medium text-lg">No active challenges yet</p>
              <p className="text-sm text-muted-foreground mt-2">
                Visit Coach to add challenges and boost your score
              </p>
            </div>
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
