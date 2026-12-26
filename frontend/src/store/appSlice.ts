import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { LanguageCode, PersonaId } from '@/data/personas';

interface AppState {
  personaId: PersonaId;
  language: LanguageCode;
}

const initialState: AppState = {
  personaId: 'ramesh',
  language: 'EN',
};

const appSlice = createSlice({
  name: 'app',
  initialState,
  reducers: {
    setPersona(state, action: PayloadAction<PersonaId>) {
      state.personaId = action.payload;
      if (action.payload === 'ramesh' && state.language === 'EN') {
        state.language = 'HINGLISH';
      }
    },
    setLanguage(state, action: PayloadAction<LanguageCode>) {
      state.language = action.payload;
    },
  },
});

export const { setPersona, setLanguage } = appSlice.actions;
export default appSlice.reducer;
