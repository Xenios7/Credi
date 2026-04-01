import { motion } from 'framer-motion';
import { AlertTriangle } from 'lucide-react';
import { Button } from './ui/button';

interface AttentionCardProps {
  title: string;
  detail: string;
  risk: "low" | "medium" | "high";
  onAdd: () => void;
  isDanger?: boolean;
}

export const AttentionCard = ({ title, detail, risk, onAdd, isDanger }: AttentionCardProps) => {
  const getRiskColor = () => {
    if (isDanger) return "bg-danger/10 text-danger";
    switch (risk) {
      case "high": return "bg-destructive/10 text-destructive";
      case "medium": return "bg-warning/10 text-warning";
      case "low": return "bg-muted text-muted-foreground";
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.01 }}
      className={`bg-card p-5 rounded-2xl shadow-sm border ${
        isDanger ? 'border-danger/30 shadow-danger/10' : 'border-border'
      }`}
    >
      <div className="flex items-start gap-3 mb-3">
        <div className={`p-2 rounded-lg flex-shrink-0 ${getRiskColor()}`}>
          <AlertTriangle className="h-4 w-4" />
        </div>
        <div className="flex-1">
          <h3 className="font-semibold text-foreground mb-1">{title}</h3>
          <p className="text-sm text-muted-foreground">{detail}</p>
        </div>
      </div>

      <div className="flex items-center justify-between">
        <span className={`text-xs px-2 py-1 rounded-full font-medium ${getRiskColor()}`}>
          {risk.toUpperCase()} RISK
        </span>
        <Button onClick={onAdd} variant="outline" size="sm">
          Add as Challenge
        </Button>
      </div>
    </motion.div>
  );
};
