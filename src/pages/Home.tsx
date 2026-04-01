import { useEffect } from 'react';
import { CircleScore } from '@/components/CircleScore';
import { WarningCard } from '@/components/WarningCard';
import { useCrediStore } from '@/store/crediStore';
import { motion } from 'framer-motion';
import { CheckCircle } from 'lucide-react';
import logo from '@/assets/logo.png';

export default function Home() {
  const { score, warnings, backendHydrated, loading, error, loadDashboard } = useCrediStore();

  useEffect(() => {
    if (!backendHydrated && !loading) {
      loadDashboard().catch(() => {
        /* error handled via store */
      });
    }
  }, [backendHydrated, loading, loadDashboard]);

  if (loading && !backendHydrated) {
    return (
      <div className="pb-20 px-4 pt-8 max-w-2xl mx-auto">
        <p className="text-muted-foreground">Loading your dashboard…</p>
      </div>
    );
  }

  if (error && !backendHydrated) {
    return (
      <div className="pb-20 px-4 pt-8 max-w-2xl mx-auto">
        <p className="text-destructive">Unable to load dashboard data: {error}</p>
      </div>
    );
  }

  return (
    <div className="pb-20 px-4 pt-8 max-w-2xl mx-auto">
      {/* Logo */}
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="flex justify-center mb-6"
      >
        <div className="relative">
          <div className="absolute inset-0 bg-primary/10 rounded-full blur-xl" />
          <img src={logo} alt="Credi Logo" className="h-24 w-24 relative" />
        </div>
      </motion.div>

      {/* Tagline */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="text-center mb-10"
      >
        <h1 className="text-3xl font-bold text-foreground mb-2 leading-tight">
          Real behavior. Real scores.<br />Real opportunity.
        </h1>
      </motion.div>

      {/* Score Circles */}
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="grid grid-cols-2 gap-5 mb-10"
      >
        <CircleScore
          label="Overall Score"
          value={score.overall}
          maxValue={1000}
          trend={score.trend}
          delta={score.delta}
        />
        <CircleScore
          label="Monthly Score"
          value={score.monthly}
          maxValue={100}
          trend={score.trend}
          delta={score.delta}
        />
      </motion.div>

      {/* Warnings Section */}
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="mb-8"
      >
        <div className="relative bg-gradient-to-br from-warning/5 via-destructive/5 to-accent/5 p-6 rounded-3xl border border-warning/10">
          <div className="flex items-center justify-between mb-5">
            <h2 className="text-2xl font-bold text-foreground">Attention Needed</h2>
            {warnings.length > 0 && (
              <span className="text-sm font-medium text-warning-foreground bg-warning px-3 py-1.5 rounded-full shadow-sm">
                {warnings.length}
              </span>
            )}
          </div>
        
        {warnings.length > 0 ? (
          <div className="space-y-4">
            {warnings.slice(0, 3).map((warning, index) => (
              <motion.div
                key={warning.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.4 + index * 0.1 }}
              >
                <WarningCard {...warning} />
              </motion.div>
            ))}
          </div>
        ) : (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.4 }}
              className="bg-success/10 border-2 border-success/20 p-8 rounded-2xl shadow-sm"
            >
              <div className="flex items-center gap-4">
                <div className="bg-success/20 p-3 rounded-full">
                  <CheckCircle className="h-7 w-7 text-success" />
                </div>
                <div>
                  <h3 className="font-bold text-success text-lg">All Clear!</h3>
                  <p className="text-sm text-success/80 mt-1">Your credit health looks great</p>
                </div>
              </div>
            </motion.div>
          )}
        </div>
      </motion.div>

    </div>
  );
}
