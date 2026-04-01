import * as Icons from 'lucide-react';
import { motion } from 'framer-motion';

interface CategoryCardProps {
  label: string;
  icon: string;
  total: number;
  budgetCap?: number;
  onClick?: () => void;
  isDanger?: boolean;
}

export const CategoryCard = ({ label, icon, total, budgetCap, onClick, isDanger }: CategoryCardProps) => {
  const IconComponent = (Icons as any)[icon] || Icons.Circle;
  const percentage = budgetCap ? (total / budgetCap) * 100 : 0;
  const isOverBudget = budgetCap && total > budgetCap;

  return (
    <motion.div
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
      onClick={onClick}
      className={`bg-card p-4 rounded-xl shadow-sm cursor-pointer ${
        isDanger ? 'ring-2 ring-danger/30 shadow-danger/20' : ''
      }`}
    >
      <div className="flex items-center gap-3 mb-3">
        <div className={`p-2 rounded-lg ${isDanger ? 'bg-danger/10' : 'bg-primary/10'}`}>
          <IconComponent className={`h-5 w-5 ${isDanger ? 'text-danger' : 'text-primary'}`} />
        </div>
        <div className="flex-1">
          <p className="text-sm font-medium text-foreground">{label}</p>
          <p className="text-lg font-bold text-foreground">€{total.toFixed(0)}</p>
        </div>
      </div>

      {budgetCap && (
        <div>
          <div className="flex justify-between text-xs text-muted-foreground mb-1">
            <span>of €{budgetCap}</span>
            <span className={isOverBudget ? "text-warning font-medium" : ""}>
              {percentage.toFixed(0)}%
            </span>
          </div>
          <div className="h-1.5 bg-muted rounded-full overflow-hidden">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${Math.min(percentage, 100)}%` }}
              transition={{ duration: 0.8, ease: "easeOut" }}
              className={`h-full ${isOverBudget ? 'bg-warning' : 'bg-primary'}`}
            />
          </div>
        </div>
      )}
    </motion.div>
  );
};
