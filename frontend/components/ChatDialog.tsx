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

  // Calculate remaining characters
  const remainingChars = 2000 - inputValue.length;

  return (
    <Dialog open={isOpen} onOpenChange={(open) => { if (!open) onClose(); }}>
      <DialogContent
        className="!fixed !left-auto !right-0 !top-0 !bottom-0 !translate-x-0 !translate-y-0 !max-w-none w-full sm:w-[420px] md:w-[480px] lg:w-[520px] h-full !max-h-full !rounded-none sm:!rounded-l-lg flex flex-col p-0 gap-0"
        onInteractOutside={(e) => e.preventDefault()}
      >
        <DialogHeader className="shrink-0 p-4 border-b bg-background">
          <DialogTitle>Chat with Todo Assistant</DialogTitle>
          <DialogDescription>
            Ask me to manage your tasks
          </DialogDescription>
        </DialogHeader>

        <div
          className="flex-1 min-h-0 p-4 overflow-y-auto"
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
              {isLoading && (
                <div className="flex items-center text-sm text-muted-foreground mt-2">
                  <Loader2 className="h-4 w-4 animate-spin mr-2" />
                  Thinking...
                </div>
              )}
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-muted-foreground text-center px-4">
              {isLoading ? 'Loading conversation...' : 'Start a conversation with the Todo Assistant'}
            </div>
          )}
        </div>

        <div className="shrink-0 p-4 border-t bg-background">
          <div className="flex gap-2">
            <Input
              ref={inputRef}
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend(); } }}
              placeholder="Type your message..."
              disabled={isLoading}
              className="flex-1"
            />
            <Button
              onClick={handleSend}
              disabled={!inputValue.trim() || isLoading || inputValue.length > 2000}
              size="icon"
              className="shrink-0"
            >
              {isLoading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
            </Button>
          </div>
          <div className="flex justify-between items-center mt-1">
            <span className="text-xs text-muted-foreground">
              Powered by AI
            </span>
            <span className={`text-xs ${
              remainingChars < 100 ? 'text-red-500' : 'text-muted-foreground'
            }`}>
              {remainingChars}/2000
            </span>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default ChatDialog;