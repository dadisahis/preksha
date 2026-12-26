import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { LanguageCode, PersonaId } from '@/data/personas';

interface AppState {
  personaId: PersonaId;
  language: LanguageCode;
  languageMode: 'auto' | 'selected';
}

const initialState: AppState = {
  personaId: 'ramesh',
  language: 'EN',
  languageMode: 'auto',
};

const appSlice = createSlice({
  name: 'app',
  initialState,
  reducers: {
    setPersona(state, action: PayloadAction<PersonaId>) {
      state.personaId = action.payload;
    },
    setLanguageMode(state, action: PayloadAction<'auto' | 'selected'>) {
      state.languageMode = action.payload;
    },
    setLanguage(state, action: PayloadAction<LanguageCode>) {
      state.language = action.payload;
      state.languageMode = 'selected';
    },
  },
});

export const { setPersona, setLanguage, setLanguageMode } = appSlice.actions;
export default appSlice.reducer;
