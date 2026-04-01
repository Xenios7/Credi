import { motion } from 'framer-motion';
import { Sparkles } from 'lucide-react';
import { Button } from './ui/button';

interface SuggestionCardProps {
  title: string;
  detail: string;
  expectedImpact?: string;
  onActivate: () => void;
}

export const SuggestionCard = ({ title, detail, expectedImpact, onActivate }: SuggestionCardProps) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.01 }}
      className="bg-card p-5 rounded-2xl shadow-sm border border-border"
    >
      <div className="flex items-start gap-3 mb-3">
        <div className="p-2 bg-primary/10 rounded-lg flex-shrink-0">
          <Sparkles className="h-4 w-4 text-primary" />
        </div>
        <div className="flex-1">
          <h3 className="font-semibold text-foreground mb-1">{title}</h3>
          <p className="text-sm text-muted-foreground">{detail}</p>
        </div>
      </div>

      <div className="flex items-center justify-between">
        {expectedImpact && (
          <span className="text-xs px-2 py-1 bg-success/10 text-success rounded-full font-medium">
            {expectedImpact}
          </span>
        )}
        <Button onClick={onActivate} size="sm" className="ml-auto">
          Activate
        </Button>
      </div>
    </motion.div>
  );
};
