import { useEffect } from 'react';
import { useCrediStore } from '@/store/crediStore';
import { CategoryCard } from '@/components/CategoryCard';
import { motion } from 'framer-motion';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export default function Spending() {
  const {
    cards,
    selectedCardId,
    setSelectedCard,
    backendHydrated,
    loading,
    error,
    loadDashboard,
  } = useCrediStore();

  useEffect(() => {
    if (!backendHydrated && !loading) {
      loadDashboard().catch(() => {
        /* error handled in store */
      });
    }
  }, [backendHydrated, loading, loadDashboard]);

  const selectedCard = cards.find((card) => card.id === selectedCardId);

  if (loading && cards.length === 0) {
    return (
      <div className="pb-20 px-4 pt-6 max-w-2xl mx-auto">
        <p className="text-muted-foreground">Loading spending insights…</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="pb-20 px-4 pt-6 max-w-2xl mx-auto">
        <p className="text-destructive">Unable to load spending data: {error}</p>
      </div>
    );
  }

  if (!selectedCard) return null;

  // Transform data for the chart
  const chartData = selectedCard.dailySeriesLastMonth.map((lastMonth, i) => ({
    day: lastMonth.day,
    lastMonth: lastMonth.amount,
    thisMonth: selectedCard.dailySeriesThisMonth[i]?.amount || 0
  }));

  return (
    <div className="pb-20 px-4 pt-6 max-w-2xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-6"
      >
        <h1 className="text-3xl font-bold text-foreground mb-2">Spending Insights</h1>
        <p className="text-muted-foreground">Compare your spending patterns</p>
      </motion.div>

      {/* Card Selector */}
      <div className="flex gap-3 mb-6">
        {cards.map((card) => (
          <motion.button
            key={card.id}
            whileTap={{ scale: 0.95 }}
            onClick={() => setSelectedCard(card.id)}
            className={`flex-1 p-4 rounded-xl font-semibold transition-all ${
              selectedCardId === card.id
                ? 'bg-primary text-primary-foreground shadow-lg'
                : 'bg-card text-foreground border border-border'
            }`}
          >
            {card.name}
          </motion.button>
        ))}
      </div>

      {/* Comparison Chart */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-card p-6 rounded-2xl shadow-md mb-6"
      >
        <h2 className="text-xl font-bold text-foreground mb-6 text-center">
          Monthly Spending Overview (€)
        </h2>
        
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis 
              dataKey="day" 
              stroke="hsl(var(--muted-foreground))"
              fontSize={12}
            />
            <YAxis 
              stroke="hsl(var(--muted-foreground))"
              fontSize={12}
              tickFormatter={(value) => `€${value}`}
            />
            <Tooltip 
              contentStyle={{
                backgroundColor: 'hsl(var(--card))',
                border: '1px solid hsl(var(--border))',
                borderRadius: '8px'
              }}
              formatter={(value: number) => [`€${value.toFixed(2)}`, '']}
            />
            <Line 
              type="monotone" 
              dataKey="lastMonth" 
              stroke="hsl(var(--chart-past))" 
              strokeWidth={2}
              dot={false}
            />
            <Line 
              type="monotone" 
              dataKey="thisMonth" 
              stroke="hsl(var(--chart-current))" 
              strokeWidth={2}
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>

        {/* Legend with totals */}
        <div className="flex justify-around mt-4 pt-4 border-t border-border">
          <div className="text-center">
            <div className="flex items-center justify-center gap-2 mb-1">
              <div className="w-3 h-3 rounded-full bg-[hsl(var(--chart-past))]" />
              <span className="text-xs text-muted-foreground">Last Month</span>
            </div>
            <p className="text-lg font-bold text-foreground">€{selectedCard.lastMonthTotal}</p>
          </div>
          <div className="text-center">
            <div className="flex items-center justify-center gap-2 mb-1">
              <div className="w-3 h-3 rounded-full bg-[hsl(var(--chart-current))]" />
              <span className="text-xs text-muted-foreground">This Month</span>
            </div>
            <p className="text-lg font-bold text-foreground">€{selectedCard.thisMonthTotal}</p>
          </div>
        </div>
      </motion.div>

      {/* Categories */}
      <div className="mb-4">
        <h2 className="text-lg font-semibold text-foreground mb-4">Spending Categories</h2>
        <div className="grid grid-cols-2 gap-3">
          {selectedCard.categories.map((category) => (
            <CategoryCard 
              key={category.key} 
              {...category} 
              isDanger={category.key === 'gambling' || category.key === 'entertainment'}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
