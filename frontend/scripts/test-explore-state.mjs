import test from 'node:test';
import assert from 'node:assert/strict';
import reducer, {
  initializeWorkspace, openedScenario, editScenario, startScenarioRequest, finishScenarioRequest, resetScenario,
} from '../src/store/exploreSlice.ts';

const request = { category: 'food_delivery', percentage: 30, start_date: '2026-06-01',
  end_date: '2026-11-30', account_ids: ['bank', 'card'], replay_account_id: 'bank' };
const artifact = { id: 'scenario', user_id: 'meera', type: 'look_back', revision: 1,
  reference_date: '2026-12-27', result: { request, reduction_paise: 601140 } };
function opened() {
  return reducer(undefined, openedScenario({ artifact, persona: 'meera', threadId: 'chat' }));
}
test('editing a draft never mutates the executed artifact', () => {
  const state = reducer(opened(), editScenario({ user: 'meera', patch: { percentage: 40 } }));
  assert.equal(state.scenarios.meera.draft.percentage, 40);
  assert.equal(state.scenarios.meera.artifact.result.request.percentage, 30);
  assert.equal(state.scenarios.meera.dirty, true);
  const reset = reducer(state, resetScenario({ user: 'meera', fallback: request }));
  assert.equal(reset.scenarios.meera.draft.percentage, 30);
  assert.equal(reset.scenarios.meera.dirty, false);
});
test('only the newest request can update the scenario', () => {
  let state = reducer(opened(), startScenarioRequest({ user: 'meera' }));
  const old = state.scenarios.meera.generation;
  state = reducer(state, editScenario({ user: 'meera', patch: { percentage: 25 } }));
  state = reducer(state, startScenarioRequest({ user: 'meera' }));
  const latest = state.scenarios.meera.generation;
  state = reducer(state, finishScenarioRequest({ user: 'meera', generation: old,
    artifact: { ...artifact, revision: 2 } }));
  assert.equal(state.scenarios.meera.pending, true);
  state = reducer(state, finishScenarioRequest({ user: 'meera', generation: latest,
    artifact: { ...artifact, revision: 2, result: { ...artifact.result, request: { ...request, percentage: 25 } } } }));
  assert.equal(state.scenarios.meera.draft.percentage, 25);
  assert.equal(state.scenarios.meera.artifact.revision, 2);
  assert.equal(state.scenarios.meera.threadId, 'chat');
});
test('explanations preserve drafts and other profiles remain isolated', () => {
  let state = reducer(opened(), initializeWorkspace({ user: 'ravi', persona: 'ravi', draft: request }));
  state = reducer(state, editScenario({ user: 'meera', patch: { percentage: 50 } }));
  state = reducer(state, startScenarioRequest({ user: 'meera', question: 'Explain this', id: 'question' }));
  const generation = state.scenarios.meera.generation;
  state = reducer(state, finishScenarioRequest({ user: 'meera', generation, artifact,
    response: { id: 'reply', answer: 'Explanation' } }));
  assert.equal(state.scenarios.meera.draft.percentage, 50);
  assert.equal(state.scenarios.meera.dirty, true);
  assert.equal(state.scenarios.ravi.artifact, null);
  assert.equal(state.scenarios.meera.messages.length, 2);
});
test('an older revision cannot replace a newer artifact', () => {
  let state = reducer(opened(), openedScenario({ artifact: { ...artifact, revision: 3 }, persona: 'meera', threadId: 'chat' }));
  state = reducer(state, openedScenario({ artifact, persona: 'meera', threadId: 'chat' }));
  assert.equal(state.scenarios.meera.artifact.revision, 3);
});
