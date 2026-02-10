/**
 * ChatMessage component displays a single message bubble in the chat interface.
 *
 * Features:
 * - Different styling for user vs assistant messages
 * - Support for dark mode
 * - Tool call result badges
 */

import React from 'react';
import { cn } from '@/lib/utils';

interface ChatMessageProps {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({
  role,
  content,
  timestamp
}) => {
  // Detect tool call patterns in the content to show badges
  const detectToolCallPattern = (content: string) => {
    const lowerContent = content.toLowerCase();

    if (lowerContent.includes('created') && (lowerContent.includes('task') || lowerContent.includes('added'))) {
      return { type: 'created', text: 'Task Created' };
    } else if (lowerContent.includes('completed') && lowerContent.includes('task')) {
      return { type: 'completed', text: 'Task Completed' };
    } else if (lowerContent.includes('deleted') && lowerContent.includes('task')) {
      return { type: 'deleted', text: 'Task Deleted' };
    } else if (lowerContent.includes('updated') && lowerContent.includes('task')) {
      return { type: 'updated', text: 'Task Updated' };
    }
    return null;
  };

  const toolCallInfo = detectToolCallPattern(content);

  return (
    <div className={cn(
      'flex mb-4',
      role === 'user' ? 'justify-end' : 'justify-start'
    )}>
      <div className={cn(
        'max-w-[80%] rounded-lg px-4 py-2',
        role === 'user'
          ? 'bg-primary text-primary-foreground ml-auto'
          : 'bg-muted mr-auto'
      )}>
        <div className="text-sm">{content}</div>

        {/* Show tool call badge if detected */}
        {toolCallInfo && (
          <div className={cn(
            'mt-2 inline-flex items-center px-2 py-1 rounded-full text-xs font-medium',
            toolCallInfo.type === 'created' || toolCallInfo.type === 'completed'
              ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-100'
              : toolCallInfo.type === 'deleted'
                ? 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-100'
                : 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-100'
          )}>
            {toolCallInfo.text}
          </div>
        )}

        {timestamp && (
          <div className={cn(
            'text-xs mt-1',
            role === 'user' ? 'text-primary-foreground/70' : 'text-muted-foreground'
          )}>
            {timestamp}
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;