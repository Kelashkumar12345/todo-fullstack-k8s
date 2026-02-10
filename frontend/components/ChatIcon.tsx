/**
 * ChatIcon component provides a premium AI assistant floating action button.
 *
 * Features:
 * - Only visible when user is authenticated
 * - Premium gradient design with glow effect
 * - Positioned fixed in bottom-right corner as floating action button
 * - Smooth hover animations and pulse effect
 */

"use client";

import React, { useState } from 'react';
import { Button } from "@/components/ui/button";
import { Bot } from "lucide-react";
import { useSession } from "@/lib/auth-client";
import ChatDialog from "./ChatDialog";

export const ChatIcon: React.FC = () => {
  const { data: session } = useSession();
  const [isDialogOpen, setIsDialogOpen] = useState(false);

  // Only render if user is authenticated
  if (!session?.user) {
    return null;
  }

  return (
    <>
      <Button
        onClick={() => setIsDialogOpen(true)}
        className="fixed bottom-6 right-6 h-14 w-14 rounded-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 shadow-xl shadow-indigo-500/25 hover:shadow-2xl hover:shadow-indigo-500/30 hover:scale-110 transition-all duration-300 z-50 animate-pulse-subtle"
        aria-label="Open AI Assistant"
      >
        <Bot className="h-6 w-6 text-white" />
      </Button>

      <ChatDialog
        isOpen={isDialogOpen}
        onClose={() => setIsDialogOpen(false)}
      />
    </>
  );
};

export default ChatIcon;