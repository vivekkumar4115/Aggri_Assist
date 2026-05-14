import { useState } from "react";
import { Button } from "./ui/Button";
import { Input } from "./ui/Input";
import { MessageCircle, X, Send, Mic, Loader2 } from "lucide-react";
import { motion, AnimatePresence } from "motion/react";
import { apiService } from "../services/apiService";

export function ChatBot() {
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: "Namaste! Main aapki AI farming assistant hoon. Aap mujhse kuch bhi pooch sakte hain. 🌾",
      sender: "bot",
    },
  ]);
  const [inputMessage, setInputMessage] = useState("");

  const suggestedPrompts = [
    "मेरी फसल में पीले पत्ते क्यों हैं?",
    "Best time to plant wheat?",
    "कीटनाशक का उपयोग कैसे करें?",
    "Weather forecast for tomorrow",
  ];

  const handleSendMessage = async (text: string = inputMessage) => {
    if (!text.trim()) return;

    const userMessage = { id: Date.now(), text, sender: "user" as const };
    setMessages((prev) => [...prev, userMessage]);
    setInputMessage("");
    setLoading(true);

    try {
      // For general chat, we use the message as the disease/query
      const data = await apiService.getRagSuggestion("General", text);
      
      const botMessage = {
        id: Date.now() + 1,
        text: data.suggestion,
        sender: "bot" as const,
      };
      
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error("ChatBot error:", error);
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          text: "Maaf kijiye, server se connect nahi ho pa raha hoon. Kripya thodi der baad koshish karein.",
          sender: "bot",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Floating Action Button */}
      <AnimatePresence>
        {!isOpen && (
          <motion.button
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            exit={{ scale: 0 }}
            onClick={() => setIsOpen(true)}
            className="fixed bottom-24 right-6 w-16 h-16 bg-gradient-to-br from-primary to-secondary rounded-full shadow-2xl flex items-center justify-center z-50 hover:scale-110 transition-transform"
          >
            <MessageCircle className="h-8 w-8 text-white" />
          </motion.button>
        )}
      </AnimatePresence>

      {/* Chat Overlay */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/40 backdrop-blur-sm z-50"
            onClick={() => setIsOpen(false)}
          >
            <motion.div
              initial={{ y: "100%" }}
              animate={{ y: 0 }}
              exit={{ y: "100%" }}
              transition={{ type: "spring", damping: 25 }}
              onClick={(e) => e.stopPropagation()}
              className="absolute bottom-0 left-0 right-0 bg-background rounded-t-3xl shadow-2xl max-h-[80vh] flex flex-col"
            >
              {/* Header */}
              <div className="bg-gradient-to-br from-primary to-secondary p-4 rounded-t-3xl flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center">
                    <MessageCircle className="h-6 w-6 text-white" />
                  </div>
                  <div>
                    <h3 className="text-white font-bold">AI Assistant</h3>
                    <p className="text-white/80 text-xs">
                      Always here to help
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => setIsOpen(false)}
                  className="text-white hover:bg-white/20 p-2 rounded-full transition-colors"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>

              {/* Messages */}
              <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {messages.map((message) => (
                  <motion.div
                    key={message.id}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className={`flex ${message.sender === "user" ? "justify-end" : "justify-start"}`}
                  >
                    <div
                      className={`max-w-[80%] p-3 rounded-2xl ${
                        message.sender === "user"
                          ? "bg-primary text-white"
                          : "bg-muted text-foreground"
                      }`}
                    >
                      <p className="text-sm">{message.text}</p>
                    </div>
                  </motion.div>
                ))}

                {/* Loading Indicator */}
                {loading && (
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="flex justify-start"
                  >
                    <div className="bg-muted p-3 rounded-2xl">
                      <Loader2 className="h-5 w-5 text-primary animate-spin" />
                    </div>
                  </motion.div>
                )}

                {/* Suggested Prompts */}
                {messages.length === 1 && !loading && (
                  <div className="pt-4">
                    <p className="text-sm text-muted-foreground mb-3">
                      Try asking:
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {suggestedPrompts.map((prompt, index) => (
                        <button
                          key={index}
                          onClick={() => handleSendMessage(prompt)}
                          className="px-4 py-2 bg-white border border-border rounded-full text-sm hover:border-primary hover:text-primary transition-colors"
                        >
                          {prompt}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Input */}
              <div className="p-4 border-t border-border">
                <div className="flex gap-2">
                  <Input
                    placeholder="Type your message..."
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
                    className="flex-1"
                  />
                  <button className="bg-muted text-primary p-3 rounded-2xl hover:bg-primary/10 transition-colors">
                    <Mic className="h-6 w-6" />
                  </button>
                  <Button
                    onClick={handleSendMessage}
                    className="px-4"
                    disabled={!inputMessage.trim()}
                  >
                    <Send className="h-5 w-5" />
                  </Button>
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
