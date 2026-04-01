import { useEffect } from 'react';
import { SuggestionCard } from '@/components/SuggestionCard';
import { AttentionCard } from '@/components/AttentionCard';
import { useCrediStore } from '@/store/crediStore';
import { motion } from 'framer-motion';
import { TrendingUp, Flame, Sparkles } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import confetti from 'canvas-confetti';
import { toast } from 'sonner';

export default function Coach() {
  const {
    score,
    suggestions,
    attentions,
    streakDays,
    activateGoal,
    activateChallenge,
    backendHydrated,
    loading,
    error,
    loadDashboard,
  } = useCrediStore();
  const navigate = useNavigate();

  useEffect(() => {
    if (!backendHydrated && !loading) {
      loadDashboard().catch(() => {
        /* error handled in store */
      });
    }
  }, [backendHydrated, loading, loadDashboard]);

  if (loading && !backendHydrated) {
    return (
      <div className="pb-20 px-4 pt-6 max-w-2xl mx-auto">
        <p className="text-muted-foreground">Loading coaching insights…</p>
      </div>
    );
  }

  if (error && !backendHydrated) {
    return (
      <div className="pb-20 px-4 pt-6 max-w-2xl mx-auto">
        <p className="text-destructive">Unable to load coach data: {error}</p>
      </div>
    );
  }

  const handleActivateSuggestion = async (suggestionId: string) => {
    try {
      await activateGoal(suggestionId);
      confetti({
        particleCount: 100,
        spread: 70,
        origin: { y: 0.6 }
      });
      toast.success("Goal activated! Check your Goals tab.");
      setTimeout(() => navigate('/goals'), 1000);
    } catch (error) {
      console.error("Failed to activate goal", error);
      toast.error("Something went wrong while activating the goal.");
    }
  };

  const handleAddChallenge = (attentionId: string) => {
    activateChallenge(attentionId);
    confetti({
      particleCount: 100,
      spread: 70,
      origin: { y: 0.6 }
    });
    toast.success("Challenge added! Check your Goals tab.");
    setTimeout(() => navigate('/goals'), 1000);
  };

  return (
    <div className="pb-20 px-4 pt-6 max-w-2xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-6"
      >
        <div className="flex items-center gap-2 mb-2">
          <Sparkles className="h-7 w-7 text-primary" />
          <h1 className="text-3xl font-bold text-foreground">Your Coach</h1>
        </div>
        <p className="text-muted-foreground">AI-powered insights to boost your score</p>
      </motion.div>

      {/* Score Card Mini */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="bg-gradient-to-br from-success/10 via-success/5 to-accent/10 p-6 rounded-2xl shadow-lg border border-success/20 mb-6"
      >
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-muted-foreground mb-2">Credit Score</p>
            <div className="flex items-center gap-3">
              <span className="text-5xl font-bold text-success" style={{ textShadow: '0 0 20px hsl(var(--success) / 0.3)' }}>{score.overall}</span>
              <div className={`flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${
                score.trend === 'up' ? 'bg-success/10 text-success' : 'bg-destructive/10 text-destructive'
              }`}>
                <TrendingUp className={`h-3 w-3 ${score.trend === 'down' ? 'rotate-180' : ''}`} />
                <span>{score.trend === 'up' ? '+' : ''}{score.delta} pts this month</span>
              </div>
            </div>
          </div>
          <div className="text-right">
            <p className="text-sm text-muted-foreground mb-1">Monthly</p>
            <span className="text-2xl font-bold text-foreground">{score.monthly}</span>
          </div>
        </div>
      </motion.div>

      {/* Streak Panel */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="bg-gradient-to-r from-accent/10 to-primary/10 p-5 rounded-2xl mb-6 border border-accent/20"
      >
        <div className="flex items-center gap-3">
          <div className="p-3 bg-accent/20 rounded-full">
            <Flame className="h-6 w-6 text-accent" />
          </div>
          <div>
            <p className="text-lg font-bold text-foreground">{streakDays} Day Streak</p>
            <p className="text-sm text-muted-foreground">Keep up the great work!</p>
          </div>
        </div>
      </motion.div>

      {/* Suggestions */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold text-foreground mb-4">Smart Moves</h2>
        <div className="space-y-3">
          {suggestions.slice(0, 2).map((suggestion) => (
            <SuggestionCard
              key={suggestion.id}
              {...suggestion}
              onActivate={() => handleActivateSuggestion(suggestion.id)}
            />
          ))}
        </div>
      </div>

      {/* Attentions */}
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-foreground mb-4">Things to Watch</h2>
        <div className="space-y-3">
          {attentions.slice(0, 2).map((attention) => (
            <AttentionCard
              key={attention.id}
              {...attention}
              onAdd={() => handleAddChallenge(attention.id)}
              isDanger={attention.id === 'att_gambling'}
            />
          ))}
        </div>
      </div>

      {/* My Progress Button */}
      <motion.button
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        onClick={() => navigate('/goals')}
        className="w-full bg-primary text-primary-foreground font-semibold py-4 rounded-2xl shadow-md mb-4"
      >
        My Progress
      </motion.button>
    </div>
  );
}
