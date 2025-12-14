// 股票相关类型
export type MarketType = 'A' | 'HK';
export type MarkerType = 'buy' | 'sell' | 'insight';
export type TradeType = 'long' | 'swing';
export type AlertDirection = 'above' | 'below';

export interface Stock {
  id: number;
  code: string;
  name: string;
  market: MarketType;
  created_at: string;
}

export interface Marker {
  id: number;
  stock_id: number;
  type: MarkerType;
  date: string;
  price: string | null;
  reason: string | null;
  trade_type: TradeType | null;
  stop_loss: string | null;
  take_profit: string | null;
  created_at: string;
  updated_at: string;
  stock?: Stock;
}

export interface PriceAlert {
  id: number;
  stock_id: number;
  target_price: string;
  direction: AlertDirection;
  note: string | null;
  is_active: boolean;
  is_triggered: boolean;
  triggered_at: string | null;
  notify_email: boolean;
  notify_wechat: boolean;
  created_at: string;
  stock?: Stock;
}

export interface KlineData {
  date: string;
  open: string;
  high: string;
  low: string;
  close: string;
  volume: string;
}

export interface TimelineItem {
  id: number;
  date: string;
  type: MarkerType;
  stock_id: number;
  stock_name: string;
  stock_code: string;
  price: string | null;
  reason: string | null;
  trade_type: TradeType | null;
  stop_loss: string | null;
  take_profit: string | null;
}

export interface StockSearchResult {
  code: string;
  name: string;
  market: MarketType;
}
