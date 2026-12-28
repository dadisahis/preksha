import { configureStore } from '@reduxjs/toolkit';
import {
  useDispatch,
  useSelector,
  type TypedUseSelectorHook,
} from 'react-redux';
import exploreReducer from './exploreSlice';
import appReducer from './appSlice';
import conversationReducer from './conversationSlice';
import simulationReducer from './simulationSlice';

export const store = configureStore({
  reducer: {
    app: appReducer,
    explore: exploreReducer,
    conversation: conversationReducer,
    simulation: simulationReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

export const useAppDispatch: () => AppDispatch = useDispatch;
export const useAppSelector: TypedUseSelectorHook<RootState> = useSelector;
