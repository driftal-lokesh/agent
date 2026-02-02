import { useState, useCallback, useEffect } from 'react';
import { Chat, Message, Model, AVAILABLE_MODELS } from '@/types/chat';
import { ChatSidebar, SidebarToggle } from './ChatSidebar';
import { ChatHeader } from './ChatHeader';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { useTheme } from '@/hooks/useTheme';
import { sendMessage } from '@/lib/api';
import { useToast } from '@/hooks/use-toast';

// LocalStorage key for chat history
const CHAT_STORAGE_KEY = 'aura-chat-history';

// Load chats from localStorage
const loadChatsFromStorage = (): Chat[] => {
  try {
    const stored = localStorage.getItem(CHAT_STORAGE_KEY);
    if (stored) {
      const parsed = JSON.parse(stored);
      return parsed.map((chat: any) => ({
        ...chat,
        createdAt: new Date(chat.createdAt),
        updatedAt: new Date(chat.updatedAt),
        messages: chat.messages.map((msg: any) => ({
          ...msg,
          timestamp: new Date(msg.timestamp),
        })),
      }));
    }
  } catch (error) {
    console.error('Failed to load chats from storage:', error);
  }
  return [];
};

// Save chats to localStorage
const saveChatsToStorage = (chats: Chat[]) => {
  try {
    localStorage.setItem(CHAT_STORAGE_KEY, JSON.stringify(chats));
  } catch (error) {
    console.error('Failed to save chats to storage:', error);
  }
};

export function ChatLayout() {
  const { theme, toggleTheme } = useTheme();
  const { toast } = useToast();
  const [chats, setChats] = useState<Chat[]>(() => loadChatsFromStorage());
  const [currentChatId, setCurrentChatId] = useState<string | null>(() => {
    const loaded = loadChatsFromStorage();
    return loaded.length > 0 ? loaded[0].id : null;
  });
  const [selectedModel, setSelectedModel] = useState<Model>(AVAILABLE_MODELS[0]);
  const [isTyping, setIsTyping] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const currentChat = chats.find((c) => c.id === currentChatId);

  // Save chats to localStorage whenever they change
  useEffect(() => {
    if (chats.length > 0) {
      saveChatsToStorage(chats);
    }
  }, [chats]);

  const handleNewChat = useCallback(async (): Promise<string> => {
    const newChatId = Date.now().toString();
    
    const newChat: Chat = {
      id: newChatId,
      title: 'New Conversation',
      messages: [],
      createdAt: new Date(),
      updatedAt: new Date(),
    };
    
    setChats((prev) => [newChat, ...prev]);
    setCurrentChatId(newChatId);
    setSidebarOpen(false);
    
    // Send greeting for new chat
    setIsTyping(true);
    try {
      const greeting = await sendMessage(newChatId, "", true);
      
      const greetingMessage: Message = {
        id: `${newChatId}-greeting`,
        role: 'assistant',
        content: greeting,
        timestamp: new Date(),
      };
      
      setChats((prev) =>
        prev.map((chat) =>
          chat.id === newChatId
            ? { ...chat, messages: [greetingMessage], updatedAt: new Date() }
            : chat
        )
      );
    } catch (error) {
      console.error('Failed to get greeting:', error);
    } finally {
      setIsTyping(false);
    }
    
    return newChatId;
  }, []);

  const sendMessageToChat = useCallback(async (chatId: string, content: string) => {
    const uniqueId = `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
    
    const userMessage: Message = {
      id: `${chatId}-${uniqueId}-user`,
      role: 'user',
      content,
      timestamp: new Date(),
    };

    // Add user message to chat
    setChats((prev) =>
      prev.map((chat) =>
        chat.id === chatId
          ? {
              ...chat,
              messages: [...chat.messages, userMessage],
              title: chat.messages.length === 0 ? content.slice(0, 40) + (content.length > 40 ? '...' : '') : chat.title,
              updatedAt: new Date(),
            }
          : chat
      )
    );

    setIsTyping(true);

    try {
      const response = await sendMessage(chatId, content);
      
      const aiMessage: Message = {
        id: `${chatId}-${uniqueId}-ai`,
        role: 'assistant',
        content: response,
        timestamp: new Date(),
      };

      setChats((prev) =>
        prev.map((chat) =>
          chat.id === chatId
            ? {
                ...chat,
                messages: [...chat.messages, aiMessage],
                updatedAt: new Date(),
              }
            : chat
        )
      );
    } catch (error) {
      console.error('Failed to send message:', error);
      
      const errorMessage: Message = {
        id: `${chatId}-${uniqueId}-error`,
        role: 'assistant',
        content: `Sorry, I encountered an error: ${error instanceof Error ? error.message : 'Unknown error'}. Please try again.`,
        timestamp: new Date(),
      };

      setChats((prev) =>
        prev.map((chat) =>
          chat.id === chatId
            ? {
                ...chat,
                messages: [...chat.messages, errorMessage],
                updatedAt: new Date(),
              }
            : chat
        )
      );
    } finally {
      setIsTyping(false);
    }
  }, []);

  const handleSendMessage = useCallback(async (content: string) => {
    let chatId = currentChatId;
    
    // If no chat is selected, create a new one first
    if (!chatId) {
      chatId = await handleNewChat();
      // Wait a bit for greeting to appear before sending user message
      await new Promise(resolve => setTimeout(resolve, 300));
    }

    await sendMessageToChat(chatId, content);
  }, [currentChatId, sendMessageToChat, handleNewChat]);

  const handleRegenerate = useCallback(async () => {
    if (!currentChatId || !currentChat) return;
    
    const messages = currentChat.messages;
    if (messages.length > 0 && messages[messages.length - 1].role === 'assistant') {
      const lastUserMessage = [...messages].reverse().find(m => m.role === 'user');
      
      if (lastUserMessage) {
        // Remove the last AI message
        setChats((prev) =>
          prev.map((chat) =>
            chat.id === currentChatId
              ? { ...chat, messages: messages.slice(0, -1), updatedAt: new Date() }
              : chat
          )
        );
        
        setIsTyping(true);
        
        try {
          const response = await sendMessage(currentChatId, lastUserMessage.content);
          
          const uniqueId = `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
          const aiMessage: Message = {
            id: `${currentChatId}-${uniqueId}-regen`,
            role: 'assistant',
            content: response,
            timestamp: new Date(),
          };

          setChats((prev) =>
            prev.map((chat) =>
              chat.id === currentChatId
                ? { ...chat, messages: [...chat.messages, aiMessage], updatedAt: new Date() }
                : chat
            )
          );
        } catch (error) {
          console.error('Failed to regenerate:', error);
        } finally {
          setIsTyping(false);
        }
      }
    }
  }, [currentChatId, currentChat]);

  const handleDeleteChat = useCallback((chatId: string) => {
    setChats((prev) => {
      const filtered = prev.filter((c) => c.id !== chatId);
      
      if (chatId === currentChatId) {
        if (filtered.length > 0) {
          setCurrentChatId(filtered[0].id);
        } else {
          setCurrentChatId(null);
          handleNewChat();
        }
      }
      
      return filtered;
    });
  }, [currentChatId, handleNewChat]);

  const handleShareChat = useCallback(() => {
    if (!currentChat) return;
    
    const chatText = currentChat.messages
      .map(msg => `${msg.role === 'user' ? 'You' : 'Agent'}: ${msg.content}`)
      .join('\n\n');
    
    navigator.clipboard.writeText(chatText).then(() => {
      toast({ title: 'Copied to clipboard!', description: 'Chat conversation has been copied.' });
    }).catch(() => {
      toast({ title: 'Failed to copy', description: 'Could not copy chat to clipboard.', variant: 'destructive' });
    });
  }, [currentChat, toast]);

  // Auto-create first chat if none exist
  useEffect(() => {
    if (chats.length === 0 && !currentChatId) {
      handleNewChat();
    }
  }, [chats.length, currentChatId]); // Removed handleNewChat from deps to avoid loop

  return (
    <div className="flex h-screen w-full overflow-hidden bg-background">
      <ChatSidebar
        chats={chats}
        currentChatId={currentChatId}
        onSelectChat={setCurrentChatId}
        onNewChat={handleNewChat}
        theme={theme}
        onToggleTheme={toggleTheme}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      
      <SidebarToggle onClick={() => setSidebarOpen(true)} />
      
      <main className="flex-1 flex flex-col min-w-0 h-full">
        <ChatHeader
          title={currentChat?.title || 'New Conversation'}
          selectedModel={selectedModel}
          onModelChange={setSelectedModel}
          onShare={handleShareChat}
          onDelete={() => currentChatId && handleDeleteChat(currentChatId)}
        />
        
        <MessageList
          messages={currentChat?.messages || []}
          isTyping={isTyping}
          onSuggestionClick={handleSendMessage}
          onRegenerate={handleRegenerate}
        />
        
        <ChatInput onSend={handleSendMessage} disabled={isTyping} />
      </main>
    </div>
  );
}
