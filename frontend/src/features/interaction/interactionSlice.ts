import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface InteractionRecord {
  id: string;
  doctorName: string;
  specialization: string;
  hospital: string;
  meetingType: string;
  meetingDate: string;
  meetingTime: string;
  discussionTopics: string[];
  productsDiscussed: string[];
  samplesDistributed: string[];
  materialsShared: string[];
  doctorSentiment: string;
  outcome: string;
  followUp: string;
  notes: string;
  aiSummary: string;
  createdAt: string;
}

interface InteractionState {
  records: InteractionRecord[];
  draft: Partial<InteractionRecord>;
}

const initialState: InteractionState = {
  records: [],
  draft: {},
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setDraft(state, action: PayloadAction<Partial<InteractionRecord>>) {
      state.draft = { ...state.draft, ...action.payload };
    },
    resetDraft(state) {
      state.draft = {};
    },
    addRecord(state, action: PayloadAction<InteractionRecord>) {
      state.records.unshift(action.payload);
    },
    setRecords(state, action: PayloadAction<InteractionRecord[]>) {
      state.records = action.payload;
    },
  },
});

export const { setDraft, resetDraft, addRecord, setRecords } = interactionSlice.actions;
export default interactionSlice.reducer;
