import { create } from 'zustand';
import type { Stock, Marker, PriceAlert } from '../types';
import { stockApi, markerApi, alertApi } from '../services/api';

interface StockStore {
  stocks: Stock[];
  currentStock: Stock | null;
  markers: Marker[];
  alerts: PriceAlert[];
  loading: boolean;

  fetchStocks: () => Promise<void>;
  setCurrentStock: (stock: Stock | null) => void;
  addStock: (data: { code: string; name: string; market: string }) => Promise<void>;
  deleteStock: (id: number) => Promise<void>;

  fetchMarkers: (stockId?: number) => Promise<void>;
  addMarker: (data: Parameters<typeof markerApi.create>[0]) => Promise<void>;
  updateMarker: (id: number, data: Partial<Marker>) => Promise<void>;
  deleteMarker: (id: number) => Promise<void>;

  fetchAlerts: (stockId?: number) => Promise<void>;
  addAlert: (data: Parameters<typeof alertApi.create>[0]) => Promise<void>;
  updateAlert: (id: number, data: Partial<PriceAlert>) => Promise<void>;
  deleteAlert: (id: number) => Promise<void>;
}

export const useStockStore = create<StockStore>((set, get) => ({
  stocks: [],
  currentStock: null,
  markers: [],
  alerts: [],
  loading: false,

  fetchStocks: async () => {
    set({ loading: true });
    try {
      const res = await stockApi.list();
      set({ stocks: res.data });
    } finally {
      set({ loading: false });
    }
  },

  setCurrentStock: (stock) => set({ currentStock: stock }),

  addStock: async (data) => {
    const res = await stockApi.add(data as Parameters<typeof stockApi.add>[0]);
    set((state) => ({ stocks: [res.data, ...state.stocks] }));
  },

  deleteStock: async (id) => {
    await stockApi.delete(id);
    set((state) => ({
      stocks: state.stocks.filter((s) => s.id !== id),
      currentStock: state.currentStock?.id === id ? null : state.currentStock,
    }));
  },

  fetchMarkers: async (stockId) => {
    set({ loading: true });
    try {
      const res = await markerApi.list(stockId ? { stock_id: stockId } : undefined);
      set({ markers: res.data });
    } finally {
      set({ loading: false });
    }
  },

  addMarker: async (data) => {
    const res = await markerApi.create(data);
    set((state) => ({ markers: [res.data, ...state.markers] }));
  },

  updateMarker: async (id, data) => {
    const res = await markerApi.update(id, data);
    set((state) => ({
      markers: state.markers.map((m) => (m.id === id ? res.data : m)),
    }));
  },

  deleteMarker: async (id) => {
    await markerApi.delete(id);
    set((state) => ({ markers: state.markers.filter((m) => m.id !== id) }));
  },

  fetchAlerts: async (stockId) => {
    set({ loading: true });
    try {
      const res = await alertApi.list(stockId ? { stock_id: stockId } : undefined);
      set({ alerts: res.data });
    } finally {
      set({ loading: false });
    }
  },

  addAlert: async (data) => {
    const res = await alertApi.create(data);
    set((state) => ({ alerts: [res.data, ...state.alerts] }));
  },

  updateAlert: async (id, data) => {
    const res = await alertApi.update(id, data);
    set((state) => ({
      alerts: state.alerts.map((a) => (a.id === id ? res.data : a)),
    }));
  },

  deleteAlert: async (id) => {
    await alertApi.delete(id);
    set((state) => ({ alerts: state.alerts.filter((a) => a.id !== id) }));
  },
}));
