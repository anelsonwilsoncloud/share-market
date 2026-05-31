import { Component, Input } from '@angular/core';
import { TickerRecommendation } from '../../models';

@Component({
  selector: 'app-recommendation-card',
  standalone: true,
  imports: [],
  templateUrl: './recommendation-card.component.html',
})
export class RecommendationCardComponent {
  @Input({ required: true }) rec!: TickerRecommendation;

  get isBuy():  boolean { return this.rec.recommendation === 'BUY'; }
  get isSell(): boolean { return this.rec.recommendation === 'SELL'; }
  get isHold(): boolean { return this.rec.recommendation === 'HOLD'; }

  get cardBorderClass(): string {
    if (this.isBuy)  return 'border-green-200 bg-green-50/30';
    if (this.isSell) return 'border-red-200 bg-red-50/30';
    return 'border-gray-200 bg-gray-50/30';
  }

  get badgeClass(): string {
    if (this.isBuy)  return 'bg-green-500 text-white';
    if (this.isSell) return 'bg-red-500 text-white';
    return 'bg-gray-400 text-white';
  }

  get confidenceClass(): string {
    if (this.isBuy)  return 'text-green-600';
    if (this.isSell) return 'text-red-600';
    return 'text-gray-500';
  }

  get barClass(): string {
    if (this.isBuy)  return 'bg-green-500';
    if (this.isSell) return 'bg-red-500';
    return 'bg-gray-400';
  }

  get targetPriceClass(): string {
    return this.isBuy ? 'text-green-700' : 'text-red-700';
  }

  /** Normalise any price string to ₹ format.
   *  Handles: "$182", "₹7786", "7786 INR", "INR 7786", "Rs. 7786", "7786.00" */
  formatPrice(price: string | null | undefined): string {
    if (!price) return '';
    // Strip known currency symbols/words from start or end
    const cleaned = price
      .replace(/^\s*(INR|Rs\.?|₹|\$|£|€|¥)\s*/iu, '')
      .replace(/\s*(INR)\s*$/iu, '')
      .trim();
    return cleaned ? `₹${cleaned}` : price;
  }

  get riskClass(): string {
    const risk = this.rec.riskLevel ?? 'MEDIUM';
    const map: Record<string, string> = {
      LOW:    'text-green-600 bg-green-50',
      MEDIUM: 'text-yellow-600 bg-yellow-50',
      HIGH:   'text-red-600 bg-red-50',
    };
    return map[risk] ?? map['MEDIUM'];
  }
}

