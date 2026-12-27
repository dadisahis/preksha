import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { PersonaId } from '@/data/personas';
import type { BreakdownView } from '@/api/visualization.generated';
import type { ConversationResponse } from '@/api/conversation';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'preksha';
  text: string;
  response?: ConversationResponse;
}

export interface ChatThread {
  id: string;
  title: string;
  messages: ChatMessage[];
}

interface ConversationState {
  views: Record<string, BreakdownView>;
  messagesByPersona: Record<PersonaId, ChatMessage[]>;
  threadsByPersona: Record<PersonaId, ChatThread[]>;
  activeThreadIdByPersona: Record<PersonaId, string | null>;
  draft: string;
}

const initialState: ConversationState = {
  views: {},
  draft: '',
  messagesByPersona: { ravi: [], meera: [], asha: [], harpreet: [] },
  threadsByPersona: { ravi: [], meera: [], asha: [], harpreet: [] },
  activeThreadIdByPersona: { ravi: null, meera: null, asha: null, harpreet: null },
};

function makeTitle(text: string): string {
  const clean = text.trim().replace(/\s+/g, ' ');
  return clean.length > 32 ? clean.slice(0, 32).trimEnd() + '…' : clean;
}

const conversationSlice = createSlice({
  name: 'conversation',
  initialState,
  reducers: {
    setChartView(state, action: PayloadAction<{ id: string; view: BreakdownView }>) {
      state.views[action.payload.id] = action.payload.view;
    },
    setDraft(state, action: PayloadAction<string>) {
      state.draft = action.payload;
    },
    addMessage(state, action: PayloadAction<{ personaId: PersonaId; message: ChatMessage }>) {
      const { personaId, message } = action.payload;
      const messages = state.messagesByPersona[personaId];
      messages.push(message);

      let threadId = state.activeThreadIdByPersona[personaId];
      const threads = state.threadsByPersona[personaId];

      if (!threadId) {
        threadId = message.id;
        state.activeThreadIdByPersona[personaId] = threadId;
        threads.unshift({
          id: threadId,
          title: makeTitle(message.text),
          messages: [...messages],
        });
      } else {
        const existing = threads.find((t) => t.id === threadId);
        if (existing) {
          existing.messages = [...messages];
        } else {
          threads.unshift({
            id: threadId,
            title: makeTitle(messages[0]?.text ?? message.text),
            messages: [...messages],
          });
        }
      }
    },
    selectThread(state, action: PayloadAction<{ personaId: PersonaId; threadId: string }>) {
      const { personaId, threadId } = action.payload;
      const thread = state.threadsByPersona[personaId].find((t) => t.id === threadId);
      if (!thread) return;
      state.activeThreadIdByPersona[personaId] = thread.id;
      state.messagesByPersona[personaId] = [...thread.messages];
      state.draft = '';
    },
    resetConversation(state, action: PayloadAction<PersonaId>) {
      const personaId = action.payload;
      state.activeThreadIdByPersona[personaId] = null;
      state.messagesByPersona[personaId] = [];
      state.draft = '';
    },
  },
});

export const { setChartView, setDraft, addMessage, selectThread, resetConversation } =
  conversationSlice.actions;
export default conversationSlice.reducer;
