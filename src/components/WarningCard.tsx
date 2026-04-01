import { AlertCircle } from 'lucide-react';
import { Button } from './ui/button';
import { motion } from 'framer-motion';

interface WarningCardProps {
  title: string;
  description: string;
  severity: "low" | "medium" | "high";
  onViewDetails?: () => void;
}

export const WarningCard = ({ title, description, severity, onViewDetails }: WarningCardProps) => {
  const getSeverityColor = () => {
    switch (severity) {
      case "high": return "bg-destructive/10 text-destructive border-destructive/30";
      case "medium": return "bg-warning/10 text-warning border-warning/30";
      case "low": return "bg-muted text-muted-foreground border-border";
    }
  };

  const getSeverityGlow = () => {
    switch (severity) {
      case "high": return "shadow-[0_0_20px_-5px_hsl(var(--destructive)/0.3)]";
      case "medium": return "shadow-[0_0_20px_-5px_hsl(var(--warning)/0.3)]";
      case "low": return "";
    }
  };

  const getSeverityLabel = () => {
    return severity.charAt(0).toUpperCase() + severity.slice(1);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.01 }}
      className={`bg-card p-4 rounded-xl shadow-sm border border-border ${getSeverityGlow()}`}
    >
      <div className="flex items-start gap-3">
        <AlertCircle className="h-5 w-5 text-warning flex-shrink-0 mt-0.5" />
        <div className="flex-1">
          <div className="flex items-start justify-between gap-2 mb-1">
            <h3 className="font-semibold text-foreground">{title}</h3>
            <span className={`text-xs px-2 py-0.5 rounded-full ${getSeverityColor()}`}>
              {getSeverityLabel()}
            </span>
          </div>
          <p className="text-sm text-muted-foreground mb-3">{description}</p>
          {onViewDetails && (
            <Button variant="outline" size="sm" onClick={onViewDetails}>
              View details
            </Button>
          )}
        </div>
      </div>
    </motion.div>
  );
};
