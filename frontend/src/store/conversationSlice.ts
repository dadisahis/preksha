import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { PersonaId } from '@/data/personas';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'preksha';
  tag?: string;
  text: string;
  summaryLeft?: string;
  summaryRight?: string;
  variant?: 'default' | 'scenario-update';
  deltaLabel?: string;
}

interface ConversationState {
  messagesByPersona: Record<PersonaId, ChatMessage[]>;
  draft: string;
}

const initialState: ConversationState = {
  draft: '',
  messagesByPersona: {
    ananya: [
      {
        id: 'a-1',
        sender: 'user',
        tag: 'Ananya · Spoken in Hinglish',
        text: '“Can I afford a three-month career break?”',
      },
      {
        id: 'a-2',
        sender: 'preksha',
        tag: 'Preksha',
        text: 'Yes — starting from ₹1,80,000 and spending ₹40,000/mo, your estimated closing balance after 3 months is ₹60,000.',
        summaryLeft: 'Base scenario',
        summaryRight: '₹60,000 left',
      },
      {
        id: 'a-3',
        sender: 'user',
        tag: 'Follow-up',
        text: '“What if I reduce my expenses by ₹5,000 every month?”',
      },
      {
        id: 'a-4',
        sender: 'preksha',
        tag: 'Preksha · Scenario updated',
        variant: 'scenario-update',
        deltaLabel: '+₹15,000 gain',
        text: 'Lowering monthly spend to ₹35,000 increases your closing balance to ₹75,000 — a ₹15,000 improvement.',
      },
    ],
    ramesh: [
      {
        id: 'r-1',
        sender: 'user',
        tag: 'Ramesh · Spoken in Hinglish',
        text: '“Agar client ne payment ek hafta late kiya, toh kya hoga?”',
      },
      {
        id: 'r-2',
        sender: 'preksha',
        tag: 'Preksha',
        text: 'Agar ₹18,000 client payment 20th ke bajaye 27th ko aata hai, toh aapka funding gap 5 days se badhkar 12 days (15th–27th) ho jayega. Peak shortfall −₹3,000 hi rahega.',
        summaryLeft: 'Delayed payment impact',
        summaryRight: '12-day gap (−₹3,000)',
      },
      {
        id: 'r-3',
        sender: 'user',
        tag: 'Follow-up',
        text: '“Kya pichhle 3 mahine mein thoda buffer rakhne se yeh bach sakta tha?”',
      },
      {
        id: 'r-4',
        sender: 'preksha',
        tag: 'Preksha · Scenario updated',
        variant: 'scenario-update',
        deltaLabel: 'Gap avoided',
        text: 'Haan — pichhle 3 mahine har mahine ₹1,000 alag rakhne se aapka starting balance ₹15,000 hota, aur 15th ko school fees ke baad bhi balance ₹0 rehta.',
      },
    ],
  },
};

const conversationSlice = createSlice({
  name: 'conversation',
  initialState,
  reducers: {
    setDraft(state, action: PayloadAction<string>) {
      state.draft = action.payload;
    },
    addMessage(
      state,
      action: PayloadAction<{ personaId: PersonaId; message: ChatMessage }>,
    ) {
      state.messagesByPersona[action.payload.personaId].push(
        action.payload.message,
      );
    },
    resetConversation(state, action: PayloadAction<PersonaId>) {
      state.messagesByPersona[action.payload] =
        initialState.messagesByPersona[action.payload];
    },
  },
});

export const { setDraft, addMessage, resetConversation } =
  conversationSlice.actions;
export default conversationSlice.reducer;
