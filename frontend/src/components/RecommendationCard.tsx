import clsx from 'clsx';
import { TrendingDown, TrendingUp, Minus, Shield, AlertTriangle, Zap } from 'lucide-react';
import type { TickerRecommendation } from '../types';

interface Props {
  rec: TickerRecommendation;
}

export function RecommendationCard({ rec }: Props) {
  const isBuy  = rec.recommendation === 'BUY';
  const isSell = rec.recommendation === 'SELL';
  const isHold = rec.recommendation === 'HOLD';

  const riskIcon = {
    LOW:    <Shield className="w-4 h-4" />,
    MEDIUM: <AlertTriangle className="w-4 h-4" />,
    HIGH:   <Zap className="w-4 h-4" />,
  }[rec.riskLevel ?? 'MEDIUM'];

  const riskColour = {
    LOW:    'text-green-600 bg-green-50',
    MEDIUM: 'text-yellow-600 bg-yellow-50',
    HIGH:   'text-red-600 bg-red-50',
  }[rec.riskLevel ?? 'MEDIUM'];

  return (
    <div
      className={clsx(
        'rounded-2xl border-2 p-5 flex flex-col gap-4 shadow-sm hover:shadow-md transition-shadow',
        isBuy  && 'border-green-200 bg-green-50/30',
        isSell && 'border-red-200 bg-red-50/30',
        isHold && 'border-gray-200 bg-gray-50/30'
      )}
    >
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <span className="text-2xl font-black text-gray-900 font-mono tracking-wide">
            {rec.symbol}
          </span>
          <div className="flex items-center gap-2 mt-1">
            <span
              className={clsx(
                'inline-flex items-center gap-1 px-3 py-0.5 rounded-full text-sm font-bold',
                isBuy  && 'bg-green-500 text-white',
                isSell && 'bg-red-500 text-white',
                isHold && 'bg-gray-400 text-white'
              )}
            >
              {isBuy  && <TrendingUp  className="w-3.5 h-3.5" />}
              {isSell && <TrendingDown className="w-3.5 h-3.5" />}
              {isHold && <Minus        className="w-3.5 h-3.5" />}
              {rec.recommendation}
            </span>
            {rec.riskLevel && (
              <span className={clsx('inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-semibold', riskColour)}>
                {riskIcon} {rec.riskLevel} RISK
              </span>
            )}
          </div>
        </div>

        {/* Confidence dial */}
        <div className="text-right">
          <div
            className={clsx(
              'text-3xl font-black',
              isBuy  && 'text-green-600',
              isSell && 'text-red-600',
              isHold && 'text-gray-500'
            )}
          >
            {rec.confidenceScore}%
          </div>
          <div className="text-xs text-gray-400 font-medium">confidence</div>
        </div>
      </div>

      {/* Prices */}
      {(rec.currentPrice || rec.targetPrice) && (
        <div className="flex gap-4 text-sm">
          {rec.currentPrice && (
            <div>
              <span className="text-gray-400 text-xs font-medium block">CURRENT</span>
              <span className="font-bold text-gray-900">{rec.currentPrice}</span>
            </div>
          )}
          {rec.targetPrice && (
            <div>
              <span className="text-gray-400 text-xs font-medium block">TARGET (12m)</span>
              <span className={clsx('font-bold', isBuy ? 'text-green-700' : 'text-red-700')}>
                {rec.targetPrice}
              </span>
            </div>
          )}
        </div>
      )}

      {/* Confidence bar */}
      <div>
        <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
          <div
            className={clsx(
              'h-full rounded-full transition-all duration-500',
              isBuy  && 'bg-green-500',
              isSell && 'bg-red-500',
              isHold && 'bg-gray-400'
            )}
            style={{ width: `${rec.confidenceScore}%` }}
          />
        </div>
      </div>

      {/* Rationale */}
      <p className="text-sm text-gray-600 leading-relaxed border-t border-gray-100 pt-3">
        {rec.rationale}
      </p>
    </div>
  );
}

