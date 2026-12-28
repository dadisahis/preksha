import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { SimulationArtifact, LookBackRequest } from '@/api/lookBack';
import type { PersonaId } from '@/data/personas';
import type { ChatMessage } from './conversationSlice';
import type { ConversationResponse } from '@/api/conversation';

export interface Workspace {
  artifact: SimulationArtifact | null;
  persona: PersonaId;
  threadId: string | null;
  draft: LookBackRequest;
  dirty: boolean;
  generation: number;
  pending: boolean;
  error: string;
  messages: ChatMessage[];
}
const copyRequest = (request: LookBackRequest): LookBackRequest => ({ ...request, account_ids: [...request.account_ids] });
interface State { scenarios: Record<string, Workspace> }
const exploreSlice = createSlice({
  name: 'explore',
  initialState: { scenarios: {} } as State,
  reducers: {
    initializeWorkspace(state, action: PayloadAction<{ user: string; persona: PersonaId; draft: LookBackRequest }>) {
      const { user, persona, draft } = action.payload;
      if (!state.scenarios[user]) state.scenarios[user] = {
        artifact: null, persona, draft, threadId: null, dirty: false, generation: 0, pending: false, error: '', messages: [],
      };
    },
    openedScenario(state, action: PayloadAction<{ artifact: SimulationArtifact; persona: PersonaId; threadId: string | null; response?: ConversationResponse }>) {
      const { artifact, persona, threadId, response } = action.payload;
      const old = state.scenarios[artifact.user_id];
      if (old?.artifact?.id === artifact.id && old.artifact.revision > artifact.revision) return;
      const same = old?.artifact?.id === artifact.id;
      state.scenarios[artifact.user_id] = {
        artifact, persona, threadId: threadId ?? (same ? old.threadId : null),
        draft: copyRequest(artifact.result.request), dirty: false, generation: (old?.generation ?? 0) + 1,
        pending: false, error: '', messages: same ? old.messages : response ? [{
          id: response.id, sender: 'preksha', text: response.answer, response,
        }] : [],
      };
    },
    editScenario(state, action: PayloadAction<{ user: string; patch: Partial<LookBackRequest> }>) {
      const entry = state.scenarios[action.payload.user];
      if (!entry) return;
      Object.assign(entry.draft, action.payload.patch);
      entry.dirty = true; entry.generation += 1; entry.pending = false; entry.error = '';
    },
    resetScenario(state, action: PayloadAction<{ user: string; fallback: LookBackRequest }>) {
      const entry = state.scenarios[action.payload.user];
      if (!entry) return;
      entry.draft = copyRequest(entry.artifact?.result.request ?? action.payload.fallback);
      entry.dirty = false; entry.pending = false; entry.error = ''; entry.generation += 1;
    },
    startScenarioRequest(state, action: PayloadAction<{ user: string; question?: string; id?: string }>) {
      const entry = state.scenarios[action.payload.user];
      if (!entry) return;
      entry.generation += 1; entry.pending = true; entry.error = '';
      if (action.payload.question) entry.messages.push({ id: action.payload.id!, sender: 'user', text: action.payload.question });
    },
    finishScenarioRequest(state, action: PayloadAction<{ user: string; generation: number; artifact?: SimulationArtifact | null; response?: ConversationResponse; error?: string }>) {
      const { user, generation, artifact, response, error } = action.payload;
      const entry = state.scenarios[user];
      if (!entry || entry.generation !== generation) return;
      entry.pending = false; entry.error = error ?? '';
      if (artifact && artifact.user_id === user && (
        !entry.artifact || entry.artifact.id !== artifact.id || artifact.revision > entry.artifact.revision
      )) {
        entry.artifact = artifact; entry.draft = copyRequest(artifact.result.request); entry.dirty = false;
      }
      if (response) entry.messages.push({ id: response.id, sender: 'preksha', text: response.answer, response });
    },
    receivedPresentation(state, action: PayloadAction<SimulationArtifact>) {
      const incoming = action.payload;
      const entry = state.scenarios[incoming.user_id];
      if (entry?.artifact?.id === incoming.id && entry.artifact.revision === incoming.revision)
        entry.artifact.presentation = incoming.presentation;
    },
    forgetScenario(state, action: PayloadAction<string>) { delete state.scenarios[action.payload]; },
  },
});
export const { openedScenario, forgetScenario, initializeWorkspace, editScenario, resetScenario, startScenarioRequest, finishScenarioRequest, receivedPresentation } = exploreSlice.actions;
export default exploreSlice.reducer;
