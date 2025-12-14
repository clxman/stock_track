import axios from 'axios';
import type { Stock, Marker, PriceAlert, KlineData, TimelineItem, StockSearchResult, MarketType, MarkerType } from '../types';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

// 股票相关API
export const stockApi = {
  search: (keyword: string, market?: MarketType) =>
    api.get<StockSearchResult[]>('/stocks/search', { params: { keyword, market } }),

  list: () => api.get<Stock[]>('/stocks'),

  get: (id: number) => api.get<Stock>(`/stocks/${id}`),

  add: (data: { code: string; name: string; market: MarketType }) =>
    api.post<Stock>('/stocks', data),

  delete: (id: number) => api.delete(`/stocks/${id}`),

  getKline: (id: number, startDate?: string, endDate?: string) =>
    api.get<KlineData[]>(`/stocks/${id}/kline`, { params: { start_date: startDate, end_date: endDate } }),

  getRealtimePrice: (id: number) => api.get<{ price: string | null }>(`/stocks/${id}/realtime`),
};

// 标记相关API
export const markerApi = {
  list: (params?: { stock_id?: number; type?: MarkerType; start_date?: string; end_date?: string }) =>
    api.get<Marker[]>('/markers', { params }),

  get: (id: number) => api.get<Marker>(`/markers/${id}`),

  create: (data: Partial<Marker> & { stock_id: number; type: MarkerType; date: string }) =>
    api.post<Marker>('/markers', data),

  update: (id: number, data: Partial<Marker>) => api.put<Marker>(`/markers/${id}`, data),

  delete: (id: number) => api.delete(`/markers/${id}`),

  exportStock: (stockId: number) => api.get(`/markers/stock/${stockId}/export`, { responseType: 'blob' }),
};

// 监控相关API
export const alertApi = {
  list: (params?: { stock_id?: number; is_active?: boolean }) =>
    api.get<PriceAlert[]>('/alerts', { params }),

  get: (id: number) => api.get<PriceAlert>(`/alerts/${id}`),

  create: (data: Partial<PriceAlert> & { stock_id: number; target_price: string; direction: string }) =>
    api.post<PriceAlert>('/alerts', data),

  update: (id: number, data: Partial<PriceAlert>) => api.put<PriceAlert>(`/alerts/${id}`, data),

  delete: (id: number) => api.delete(`/alerts/${id}`),
};

// 时间线相关API
export const timelineApi = {
  get: (params?: { stock_id?: number; type?: MarkerType; start_date?: string; end_date?: string }) =>
    api.get<TimelineItem[]>('/timeline', { params }),

  export: (params?: { stock_id?: number; type?: MarkerType; start_date?: string; end_date?: string }) =>
    api.get('/timeline/export', { params, responseType: 'blob' }),
};

export default api;
