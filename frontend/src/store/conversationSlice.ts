import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { PersonaId } from '@/data/personas';
import type { ConversationResponse } from '@/api/conversation';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'preksha';
  text: string;
  response?: ConversationResponse;
}
interface ConversationState {
  messagesByPersona: Record<PersonaId, ChatMessage[]>;
  draft: string;
}
const initialState: ConversationState = {
  draft: '',
  messagesByPersona: { ananya: [], ramesh: [] },
};
const conversationSlice = createSlice({
  name: 'conversation', initialState,
  reducers: {
    setDraft(state, action: PayloadAction<string>) {
      state.draft = action.payload;
    },
    addMessage(state, action: PayloadAction<{ personaId: PersonaId; message: ChatMessage }>) {
      state.messagesByPersona[action.payload.personaId].push(action.payload.message);
    },
    resetConversation(state, action: PayloadAction<PersonaId>) {
      state.messagesByPersona[action.payload] = [];
      state.draft = '';
    },
  },
});
export const { setDraft, addMessage, resetConversation } = conversationSlice.actions;
export default conversationSlice.reducer;
