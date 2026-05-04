import { useFieldArray, useForm, type SubmitHandler } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Plus, Trash2, TrendingUp, TrendingDown, Search } from 'lucide-react';
import type { Action, AnalysisFormValues } from '../types';

const schema = z.object({
  tickers: z
    .array(z.object({ symbol: z.string().min(1, 'Symbol required').max(10) }))
    .min(5, 'Please enter at least 5 ticker symbols'),
  action: z.enum(['BUY', 'SELL']),
});

interface Props {
  onSubmit: (tickers: string[], action: Action) => void;
  isLoading: boolean;
}

export function TickerForm({ onSubmit, isLoading }: Props) {
  const {
    register,
    handleSubmit,
    control,
    watch,
    setValue,
    formState: { errors },
  } = useForm<AnalysisFormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      tickers: [
        { symbol: '' },
        { symbol: '' },
        { symbol: '' },
        { symbol: '' },
        { symbol: '' },
      ],
      action: 'BUY',
    },
  });

  const { fields, append, remove } = useFieldArray({ control, name: 'tickers' });
  const selectedAction = watch('action');

  const handleFormSubmit: SubmitHandler<AnalysisFormValues> = (values) => {
    const tickers = values.tickers.map((t) => t.symbol.toUpperCase().trim());
    onSubmit(tickers, values.action);
  };

  return (
    <form onSubmit={handleSubmit(handleFormSubmit)} className="space-y-6">
      {/* ── BUY / SELL Toggle ──────────────────────────────── */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Analysis Mode
        </label>
        <div className="flex gap-3">
          {(['BUY', 'SELL'] as Action[]).map((mode) => (
            <button
              key={mode}
              type="button"
              onClick={() => setValue('action', mode)}
              className={`flex-1 flex items-center justify-center gap-2 py-3 px-6 rounded-xl font-bold text-lg transition-all duration-200 border-2 ${
                selectedAction === mode
                  ? mode === 'BUY'
                    ? 'bg-green-500 border-green-500 text-white shadow-lg shadow-green-200'
                    : 'bg-red-500 border-red-500 text-white shadow-lg shadow-red-200'
                  : 'bg-white border-gray-200 text-gray-500 hover:border-gray-300'
              }`}
            >
              {mode === 'BUY' ? (
                <TrendingUp className="w-5 h-5" />
              ) : (
                <TrendingDown className="w-5 h-5" />
              )}
              {mode}
            </button>
          ))}
        </div>
      </div>

      {/* ── Ticker Inputs ──────────────────────────────────── */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Stock Tickers{' '}
          <span className="text-gray-400 font-normal">(minimum 5)</span>
        </label>
        <div className="space-y-2">
          {fields.map((field, index) => (
            <div key={field.id} className="flex gap-2">
              <div className="flex-1 relative">
                <input
                  {...register(`tickers.${index}.symbol`)}
                  placeholder={`e.g. AAPL, TSLA, GOOGL`}
                  className="w-full px-4 py-2.5 border border-gray-200 rounded-lg text-sm uppercase font-mono tracking-wider focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              {fields.length > 5 && (
                <button
                  type="button"
                  onClick={() => remove(index)}
                  className="p-2.5 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </div>
          ))}
        </div>

        {errors.tickers && (
          <p className="mt-1 text-sm text-red-500">
            {Array.isArray(errors.tickers)
              ? 'Please fill in all ticker symbols'
              : errors.tickers.message}
          </p>
        )}

        <button
          type="button"
          onClick={() => append({ symbol: '' })}
          className="mt-3 flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-700 font-medium"
        >
          <Plus className="w-4 h-4" />
          Add another ticker
        </button>
      </div>

      {/* ── Submit ─────────────────────────────────────────── */}
      <button
        type="submit"
        disabled={isLoading}
        className={`w-full flex items-center justify-center gap-2 py-3.5 px-6 rounded-xl font-bold text-white text-base transition-all duration-200 ${
          isLoading
            ? 'bg-gray-400 cursor-not-allowed'
            : selectedAction === 'BUY'
            ? 'bg-green-600 hover:bg-green-700 shadow-lg shadow-green-200 hover:shadow-xl'
            : 'bg-red-600 hover:bg-red-700 shadow-lg shadow-red-200 hover:shadow-xl'
        }`}
      >
        {isLoading ? (
          <>
            <span className="animate-spin w-5 h-5 border-2 border-white border-t-transparent rounded-full inline-block" />
            Starting Analysis…
          </>
        ) : (
          <>
            <Search className="w-5 h-5" />
            Analyse Stocks ({selectedAction})
          </>
        )}
      </button>
    </form>
  );
}

