import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { ExploreMode } from '@/data/personas';

interface SimulationState {
  exploreMode: ExploreMode;
  lookAheadMonths: 3 | 6 | 12;
  expenseReduction: number; // e.g. 0 or 5000
  breakDurationMonths: number;
  clientPaymentDelayed: boolean; // Ramesh toggle: false=20th (baseline), true=27th (delayed)
  lookBackRange: '3M' | '6M' | '1Y';
  foodReductionPercent: number; // 10..50
}

const initialState: SimulationState = {
  exploreMode: 'look-ahead',
  lookAheadMonths: 3,
  expenseReduction: 5000,
  breakDurationMonths: 3,
  clientPaymentDelayed: false,
  lookBackRange: '6M',
  foodReductionPercent: 30,
};

const simulationSlice = createSlice({
  name: 'simulation',
  initialState,
  reducers: {
    setExploreMode(state, action: PayloadAction<ExploreMode>) {
      state.exploreMode = action.payload;
    },
    setLookAheadMonths(state, action: PayloadAction<3 | 6 | 12>) {
      state.lookAheadMonths = action.payload;
    },
    toggleExpenseReduction(state) {
      state.expenseReduction = state.expenseReduction > 0 ? 0 : 5000;
    },
    setExpenseReduction(state, action: PayloadAction<number>) {
      state.expenseReduction = Math.max(0, action.payload);
    },
    setBreakDurationMonths(state, action: PayloadAction<number>) {
      state.breakDurationMonths = Math.min(12, Math.max(1, action.payload));
    },
    setClientPaymentDelayed(state, action: PayloadAction<boolean>) {
      state.clientPaymentDelayed = action.payload;
    },
    setLookBackRange(state, action: PayloadAction<'3M' | '6M' | '1Y'>) {
      state.lookBackRange = action.payload;
    },
    setFoodReductionPercent(state, action: PayloadAction<number>) {
      state.foodReductionPercent = Math.min(50, Math.max(10, action.payload));
    },
  },
});

export const {
  setExploreMode,
  setLookAheadMonths,
  toggleExpenseReduction,
  setExpenseReduction,
  setBreakDurationMonths,
  setClientPaymentDelayed,
  setLookBackRange,
  setFoodReductionPercent,
} = simulationSlice.actions;

export default simulationSlice.reducer;
