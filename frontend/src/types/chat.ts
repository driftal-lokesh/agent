export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export interface Chat {
  id: string;
  title: string;
  messages: Message[];
  token?: string;  // OAuth token for this chat session
  createdAt: Date;
  updatedAt: Date;
}

export interface Model {
  id: string;
  name: string;
  description: string;
}

export const AVAILABLE_MODELS: Model[] = [
  { id: 'gpt-4o', name: 'GPT-4o', description: 'Most capable model' },
  { id: 'claude-3.5', name: 'Claude 3.5 Sonnet', description: 'Fast & intelligent' },
  { id: 'grok-2', name: 'Grok-2', description: 'Real-time knowledge' },
  { id: 'gemini-pro', name: 'Gemini Pro', description: 'Google\'s best' },
];

export const SUGGESTION_PROMPTS = [
  'Set filters to test data',
  'I want to configure user ID 932187',
  'Run in full mode',
  'Configure filters and run in manual mode',
];
