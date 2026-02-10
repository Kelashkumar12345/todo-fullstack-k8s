/**
 * ChatDialog component provides the main chat interface using shadcn/ui Sheet.
 *
 * Features:
 * - Slides from right side of screen
 * - Full height on desktop, full screen on mobile
 * - Message history loading
 * - Input field with send button
 * - Loading indicators
 * - Dark mode support
 */

import React, { useState, useEffect, useRef } from 'react';
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Send, Loader2 } from "lucide-react";
import { ChatMessage } from "./ChatMessage";
import { useSession } from "@/lib/auth-client";
import { toast } from "sonner";
import { api } from "@/lib/api";

interface Message {
  id?: number;
  role: 'user' | 'assistant';
  content: string;
  created_at?: string;
}

interface ChatDialogProps {
  isOpen: boolean;
  onClose: () => void;
}

export const ChatDialog: React.FC<ChatDialogProps> = ({ isOpen, onClose }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<number | null>(null);
  const { data: session } = useSession();
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Load conversation history when dialog opens
  useEffect(() => {
    if (isOpen && session?.user?.id) {
      loadConversationHistory();
    } else {
      setMessages([]);
    }
  }, [isOpen, session]);

  // Auto-focus input when dialog opens
  useEffect(() => {
    if (isOpen && inputRef.current) {
      setTimeout(() => {
        inputRef.current?.focus();
      }, 100);
    }
  }, [isOpen]);

  // Scroll to bottom when messages change
  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }
  }, [messages]);

  const loadConversationHistory = async () => {
    if (!session?.user?.id) return;

    try {
      setIsLoading(true);

      // Get the latest conversation ID
      const latestConvId = await api.chat.getLatestConversation(session.user.id);
      setConversationId(latestConvId);

      if (latestConvId) {
        // Get messages for this conversation
        const convMessages = await api.chat.getMessages(session.user.id, latestConvId);

        // Transform to our message format
        const transformedMessages: Message[] = convMessages.map(msg => ({
          id: msg.id,
          role: msg.role as 'user' | 'assistant',
          content: msg.content,
          created_at: msg.created_at
        }));

        setMessages(transformedMessages);
      } else {
        setMessages([]);
      }
    } catch (error: any) {
      console.error('Error loading conversation history:', error);

      // Handle specific error cases
      if (error.message.includes('401') || error.message.includes('Unauthorized')) {
        toast.error("Session expired. Redirecting to login...");
        // In a real app, you'd redirect to login
      } else {
        setMessages([{ role: 'assistant', content: 'Sorry, I had trouble loading the conversation history. Starting fresh.' }]);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleSend = async () => {
    // DEBUG: Log initial state
    console.log('[ChatDialog] handleSend called', {
      sessionUserId: session?.user?.id,
      inputValue,
      inputLength: inputValue.length,
      isLoading,
      conversationId,
    });

    // Validate input
    if (!inputValue.trim()) {
      console.log('[ChatDialog] Aborted: empty input');
      return;
    }
    if (inputValue.trim().length > 2000) {
      console.log('[ChatDialog] Aborted: message too long');
      toast.error("Message is too long. Please keep it under 2000 characters.");
      return;
    }

    if (!session?.user?.id) {
      console.error('[ChatDialog] Aborted: no session.user.id', session);
      toast.error("Not authenticated. Please log in.");
      return;
    }

    if (isLoading) {
      console.log('[ChatDialog] Aborted: already loading');
      return;
    }

    const userMessage: Message = {
      role: 'user',
      content: inputValue.trim(),
    };

    // Add user message optimistically
    const newMessages = [...messages, userMessage];
    setMessages(newMessages);
    setInputValue('');
    setIsLoading(true);

    try {
      // DEBUG: Log API call details
      console.log('[ChatDialog] Sending chat request...', {
        userId: session.user.id,
        message: userMessage.content,
        conversationId: conversationId || undefined,
      });

      // Send to chat API
      const response: any = await api.chat.post(
        session.user.id,
        userMessage.content,
        conversationId || undefined
      );

      console.log('[ChatDialog] Chat response received:', response);

      // Update conversation ID if it's new
      if (response.conversation_id && !conversationId) {
        console.log('[ChatDialog] Setting new conversation_id:', response.conversation_id);
        setConversationId(response.conversation_id);
      }

      // Add assistant response
      const assistantMessage: Message = {
        role: 'assistant',
        content: response.response,
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error: any) {
      console.error('[ChatDialog] Error sending message:', {
        error,
        errorMessage: error.message,
        errorStack: error.stack,
        errorType: error.constructor.name,
      });

      // Check if it's a 401 error and handle appropriately
      if (error.message.includes('401') || error.message.includes('Unauthorized')) {
        toast.error("Session expired. Please log in again.");
        // In a real app, you'd redirect to login
      } else {
        // Add error message to chat
        const errorMessage: Message = {
          role: 'assistant',
          content: 'Sorry, I\'m having trouble right now. Please try again shortly.',
        };

        setMessages(prev => [...prev, errorMessage]);

        // Show toast notification with more details
        toast.error(`Failed to send message: ${error.message || 'Unknown error'}`);
      }
    } finally {
      setIsLoading(false);
      console.log('[ChatDialog] handleSend completed');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Calculate remaining characters
  const remainingChars = 2000 - inputValue.length;

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent
        className="w-full sm:w-[400px] md:w-[500px] lg:w-[600px] flex flex-col max-h-[90vh] p-0"
        style={{ margin: 0, right: 0, top: 0, bottom: 0, height: '100vh', maxHeight: '100vh' }}
      >
        <DialogHeader className="p-4 border-b sticky top-0 bg-background z-10">
          <DialogTitle>Chat with Todo Assistant</DialogTitle>
          <DialogDescription>
            Start a conversation with the Todo Assistant
          </DialogDescription>
        </DialogHeader>

        <div
          className="flex-1 p-4 overflow-y-auto"
          ref={scrollAreaRef}
        >
          {messages.length > 0 ? (
            <div className="space-y-4">
              {messages.map((msg, index) => (
                <ChatMessage
                  key={index}
                  role={msg.role}
                  content={msg.content}
                  timestamp={msg.created_at}
                />
              ))}
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-muted-foreground">
              {isLoading ? 'Loading conversation...' : 'Start a conversation with the Todo Assistant'}
            </div>
          )}

          {isLoading && messages.length > 0 && (
            <div className="flex items-center text-sm text-muted-foreground">
              <Loader2 className="h-4 w-4 animate-spin mr-2" />
              Thinking...
            </div>
          )}
        </div>

        <div className="p-4 border-t">
          <div className="relative">
            <div className="flex space-x-2">
              <Input
                ref={inputRef}
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message..."
                disabled={isLoading}
              />
              <Button
                onClick={handleSend}
                disabled={!inputValue.trim() || isLoading || inputValue.length > 2000}
                size="icon"
              >
                {isLoading ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Send className="h-4 w-4" />
                )}
              </Button>
            </div>

            {/* Character counter */}
            <div className={`text-xs mt-1 text-right ${
              remainingChars < 100 ? 'text-red-500' : 'text-muted-foreground'
            }`}>
              {remainingChars}/2000
            </div>
          </div>
          <div className="text-xs text-muted-foreground mt-2 text-center">
            Powered by AI - responses may vary
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default ChatDialog;