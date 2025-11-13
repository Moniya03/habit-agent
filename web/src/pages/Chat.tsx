import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { habitService, rlService } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import type { Habit, RLRecommendResponse } from "@/types";
import { Bot, Send, Sparkles, TrendingUp, User } from "lucide-react";
import { useEffect, useRef, useState } from "react";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  action?: string;
}

export function Chat() {
  const { user } = useAuthStore();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [habits, setHabits] = useState<Habit[]>([]);
  const [selectedHabitId, setSelectedHabitId] = useState<string>("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (user) {
      loadHabits();
    }

    // Add welcome message
    setMessages([
      {
        id: "welcome",
        role: "assistant",
        content:
          "👋 Hi! I'm your AI HabitCoach powered by reinforcement learning. Select a habit and tell me how you're feeling or ask for advice!",
        timestamp: new Date().toISOString(),
      },
    ]);
  }, [user]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const loadHabits = async () => {
    try {
      const habitList = await habitService.getAll();
      setHabits(habitList);
      if (habitList.length > 0 && !selectedHabitId) {
        setSelectedHabitId(habitList[0].id);
      }
    } catch (error) {
      console.error("Error loading habits:", error);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || !user || !selectedHabitId) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: input,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    const currentInput = input;
    setInput("");
    setLoading(true);

    try {
      // Use RL service to get recommendation
      const response: RLRecommendResponse = await rlService.chatWithCoach(
        currentInput,
        user.id,
        selectedHabitId
      );

      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response.message,
        timestamp: new Date().toISOString(),
        action: response.action,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error: any) {
      console.error("Error sending message:", error);

      // Extract error message from response if available
      let errorContent =
        "I'm sorry, I'm having trouble responding right now. Please try again.";

      if (error?.response?.data?.detail) {
        // Backend returned an error with detail
        errorContent = `❌ ${error.response.data.detail}`;
      } else if (error?.message) {
        // Generic error message
        errorContent = `❌ Error: ${error.message}`;
      }

      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: errorContent,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const selectedHabit = habits.find((h) => h.id === selectedHabitId);

  const getActionBadge = (action?: string) => {
    if (!action) return null;

    const actionColors: Record<string, string> = {
      send_reminder: "bg-blue-500",
      send_tip: "bg-purple-500",
      send_quote: "bg-pink-500",
      send_celebration: "bg-green-500",
      send_reflection_question: "bg-yellow-500",
      reduce_load: "bg-orange-500",
      switch_to_easy_variant: "bg-indigo-500",
      stay_silent: "bg-gray-500",
      show_dashboard_notification: "bg-teal-500",
      schedule_future_reminder: "bg-cyan-500",
    };

    const color = actionColors[action] || "bg-gray-500";
    const label = action.replace(/_/g, " ").replace(/^send /, "");

    return (
      <Badge className={`${color} text-xs capitalize mt-2`}>
        <Sparkles className="w-3 h-3 mr-1" />
        {label}
      </Badge>
    );
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">AI Coach</h1>
        <p className="text-muted-foreground mt-1">
          Get personalized motivation powered by reinforcement learning
        </p>
      </div>

      <div className="grid gap-4 lg:grid-cols-4">
        {/* Chat Area */}
        <Card className="lg:col-span-3">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="w-5 h-5 text-primary" />
                  Chat with your AI Coach
                </CardTitle>
                <CardDescription>
                  RL-powered recommendations based on your progress
                </CardDescription>
              </div>
              <Select
                value={selectedHabitId}
                onValueChange={setSelectedHabitId}
              >
                <SelectTrigger className="w-[200px]">
                  <SelectValue placeholder="Select a habit" />
                </SelectTrigger>
                <SelectContent>
                  {habits.map((habit) => (
                    <SelectItem key={habit.id} value={habit.id}>
                      {habit.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </CardHeader>
          <CardContent>
            {selectedHabit && (
              <div className="mb-4 p-3 bg-muted/50 rounded-lg flex items-center gap-2 text-sm">
                <TrendingUp className="w-4 h-4 text-primary" />
                <span>
                  Coaching for: <strong>{selectedHabit.name}</strong>
                </span>
              </div>
            )}

            {/* Messages */}
            <div className="h-[500px] overflow-y-auto mb-4 space-y-4 p-4 bg-muted/30 rounded-lg">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex gap-3 ${
                    message.role === "user" ? "justify-end" : "justify-start"
                  }`}
                >
                  {message.role === "assistant" && (
                    <div className="w-8 h-8 rounded-full bg-primary text-primary-foreground flex items-center justify-center flex-shrink-0">
                      <Bot className="w-4 h-4" />
                    </div>
                  )}
                  <div
                    className={`max-w-[80%] rounded-lg p-3 ${
                      message.role === "user"
                        ? "bg-primary text-primary-foreground"
                        : "bg-card border border-border"
                    }`}
                  >
                    <p className="text-sm whitespace-pre-wrap">
                      {message.content}
                    </p>
                    <div className="flex items-center gap-2 mt-2">
                      <p
                        className={`text-xs ${
                          message.role === "user"
                            ? "text-primary-foreground/70"
                            : "text-muted-foreground"
                        }`}
                      >
                        {new Date(message.timestamp).toLocaleTimeString([], {
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </p>
                      {message.action && getActionBadge(message.action)}
                    </div>
                  </div>
                  {message.role === "user" && (
                    <div className="w-8 h-8 rounded-full bg-secondary text-secondary-foreground flex items-center justify-center flex-shrink-0">
                      <User className="w-4 h-4" />
                    </div>
                  )}
                </div>
              ))}
              {loading && (
                <div className="flex gap-3 justify-start">
                  <div className="w-8 h-8 rounded-full bg-primary text-primary-foreground flex items-center justify-center">
                    <Bot className="w-4 h-4" />
                  </div>
                  <div className="bg-card border border-border rounded-lg p-3">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" />
                      <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce delay-100" />
                      <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce delay-200" />
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <div className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder={
                  selectedHabitId
                    ? "Type your message..."
                    : "Select a habit first..."
                }
                disabled={loading || !selectedHabitId}
              />
              <Button
                onClick={handleSend}
                disabled={loading || !input.trim() || !selectedHabitId}
              >
                <Send className="w-4 h-4" />
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Suggestions */}
        <Card className="lg:col-span-1">
          <CardHeader>
            <CardTitle className="text-lg">Quick Questions</CardTitle>
            <CardDescription className="text-xs">
              Click to send suggested prompts
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            {[
              "I'm feeling unmotivated today",
              "I missed a day, what should I do?",
              "Give me a motivational tip",
              "How am I doing with my habit?",
              "I want to make my habit easier",
            ].map((suggestion) => (
              <Button
                key={suggestion}
                variant="outline"
                size="sm"
                className="w-full justify-start text-left h-auto py-2"
                onClick={() => setInput(suggestion)}
                disabled={!selectedHabitId}
              >
                {suggestion}
              </Button>
            ))}
          </CardContent>
        </Card>
      </div>

      {/* Info Banner */}
      <Card className="bg-primary/5 border-primary/20">
        <CardContent className="pt-6">
          <div className="flex items-start gap-3">
            <Sparkles className="w-5 h-5 text-primary mt-0.5" />
            <div>
              <h3 className="font-semibold mb-1">
                AI Coach with Reinforcement Learning
              </h3>
              <p className="text-sm text-muted-foreground">
                Your AI coach uses UCB1 reinforcement learning to provide
                personalized motivation based on what works best for you. Each
                interaction helps the AI learn your preferences!
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
