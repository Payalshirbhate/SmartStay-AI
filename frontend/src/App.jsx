import { useState, useEffect, useRef, useMemo, useCallback } from "react";

import {
  Hotel,
  Menu,
  SquarePen,
  BedDouble,
  Calculator,
  Building2,
  ConciergeBell,
} from "lucide-react";

import {
  sendMessage,
  getChatSessions,
  getChatSession,
  deleteChatSession,
} from "./services/api";

import Sidebar from "./components/Sidebar";
import Composer from "./components/Composer";
import MessageItem from "./components/MessageItem";

import "./App.css";


// Format date

const formatIsoDate = (date) => {
  const year = date.getFullYear();

  const month = String(
    date.getMonth() + 1
  ).padStart(2, "0");

  const day = String(
    date.getDate()
  ).padStart(2, "0");

  return `${year}-${month}-${day}`;
};


// Generate upcoming stay dates

const getUpcomingStayRange = () => {
  const checkInDate = new Date();

  checkInDate.setDate(
    checkInDate.getDate() + 1
  );

  const checkOutDate = new Date(checkInDate);

  checkOutDate.setDate(
    checkOutDate.getDate() + 3
  );

  return {
    checkIn: formatIsoDate(checkInDate),
    checkOut: formatIsoDate(checkOutDate),
  };
};


// Generate persistent browser ID

const getClientId = () => {
  let clientId = localStorage.getItem(
    "smartstay_client_id"
  );

  if (!clientId) {
    clientId = crypto.randomUUID();

    localStorage.setItem(
      "smartstay_client_id",
      clientId
    );
  }

  return clientId;
};


function App() {

  // Chat states

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);


  // Sidebar states

  const [sidebarCollapsed, setSidebarCollapsed] =
    useState(false);

  const [mobileMenuOpen, setMobileMenuOpen] =
    useState(false);


  // Session and client states

  const [sessionId, setSessionId] = useState(
    () => crypto.randomUUID()
  );

  const [clientId] = useState(getClientId);


  // Chat history states

  const [chatSessions, setChatSessions] =
    useState([]);

  const [historyLoading, setHistoryLoading] =
    useState(false);

  const [historyError, setHistoryError] =
    useState("");


  // References

  const bottomRef = useRef(null);
  const busyRef = useRef(false);


  // Combined loading state

  const isBusy = loading || historyLoading;


  // Retrieve chat history

  const refreshChatSessions = useCallback(async () => {
    try {
      const sessions = await getChatSessions(
        clientId
      );

      setChatSessions(sessions);
      setHistoryError("");

    } catch (error) {
      console.error(
        "Failed to load chat history:",
        error
      );

      setHistoryError(
        "Unable to load chat history."
      );
    }
  }, [clientId]);


  // Load history when application starts

  useEffect(() => {
    refreshChatSessions();
  }, [refreshChatSessions]);


  // Welcome screen suggestions

  const suggestions = useMemo(() => {
    const { checkIn, checkOut } =
      getUpcomingStayRange();

    return [
      {
        id: "availability",
        title: "Room Availability",
        subtitle:
          "Check Deluxe room openings for upcoming dates",
        icon: BedDouble,
        prompt:
          `Is a Deluxe room available from ${checkIn} to ${checkOut} for 2 guests?`,
      },
      {
        id: "cost",
        title: "Estimate Stay Cost",
        subtitle:
          "Calculate nightly rates for an Executive Suite",
        icon: Calculator,
        prompt:
          `Estimate the cost of an Executive Suite from ${checkIn} to ${checkOut} for 2 guests.`,
      },
      {
        id: "facilities",
        title: "Hotel Facilities",
        subtitle:
          "Explore amenities, dining, and check-in policies",
        icon: Building2,
        prompt:
          "What facilities and amenities are available at the hotel?",
      },
      {
        id: "services",
        title: "Guest Services",
        subtitle:
          "Request housekeeping, extra towels, or room service",
        icon: ConciergeBell,
        prompt:
          "Send extra towels to room 101.",
      },
    ];
  }, []);


  // Automatically scroll to latest message

  useEffect(() => {
    if (messages.length === 0 && !loading) {
      return;
    }

    const prefersReducedMotion =
      window.matchMedia?.(
        "(prefers-reduced-motion: reduce)"
      )?.matches;

    bottomRef.current?.scrollIntoView({
      behavior: prefersReducedMotion
        ? "auto"
        : "smooth",
    });

  }, [messages, loading]);


  // Open previous conversation

  const handleOpenChat = async (
    selectedSessionId
  ) => {
    if (busyRef.current) return;

    busyRef.current = true;
    setHistoryLoading(true);

    try {
      const conversation = await getChatSession(
        selectedSessionId,
        clientId
      );

      const restoredMessages =
        conversation.messages.map((message) => {
          const response =
            message.response_data || {};

          return {
            role: message.role,
            content: message.content,
            intent: response.intent,
            sources: response.sources || [],
            data: response.data,
            requiresConfirmation: false,
            isError: response.intent === "error",
          };
        });

      setSessionId(conversation.id);
      setMessages(restoredMessages);
      setInput("");
      setMobileMenuOpen(false);
      setHistoryError("");

    } catch (error) {
      console.error(
        "Failed to open chat:",
        error
      );

      setHistoryError(
        "Unable to open this conversation."
      );

    } finally {
      busyRef.current = false;
      setHistoryLoading(false);
    }
  };


  // Delete conversation

  const handleDeleteChat = async (
    selectedSessionId
  ) => {
    if (busyRef.current) return;

    const confirmed = window.confirm(
      "Are you sure you want to delete this conversation?"
    );

    if (!confirmed) return;

    busyRef.current = true;
    setHistoryLoading(true);

    try {
      await deleteChatSession(
        selectedSessionId,
        clientId
      );

      // Clear current chat if it was deleted

      if (selectedSessionId === sessionId) {
        setMessages([]);
        setSessionId(crypto.randomUUID());
        setInput("");
      }

      await refreshChatSessions();

    } catch (error) {
      console.error(
        "Failed to delete chat:",
        error
      );

      setHistoryError(
        "Unable to delete this conversation."
      );

    } finally {
      busyRef.current = false;
      setHistoryLoading(false);
    }
  };


  // Send message to backend

  const handleSend = async (text = input) => {
    const message = text.trim();

    if (!message || busyRef.current) return;

    busyRef.current = true;
    setLoading(true);
    setInput("");

    // Display user message

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: message,
      },
    ]);

    try {
      const result = await sendMessage(
        message,
        sessionId,
        clientId
      );

      // Display assistant response

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result.answer,
          intent: result.intent,
          sources: result.sources || [],
          data: result.data,
          requiresConfirmation:
            result.requires_confirmation,
          isError: result.intent === "error",
        },
      ]);

      // Refresh sidebar history

      await refreshChatSessions();

    } catch (error) {
      console.error(error);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content:
            "Unable to complete your request. Please check that FastAPI and LM Studio are running.",
          isError: true,
        },
      ]);

    } finally {
      busyRef.current = false;
      setLoading(false);
    }
  };


  // Start a new conversation

  const resetChat = () => {
    if (busyRef.current) return;

    setMessages([]);
    setSessionId(crypto.randomUUID());
    setInput("");
    setMobileMenuOpen(false);
  };


  const hasConversation = messages.length > 0;


  return (
    <div className="workspace">

      {/* Sidebar */}

      <Sidebar
        collapsed={sidebarCollapsed}
        mobileOpen={mobileMenuOpen}
        loading={isBusy}
        onToggleCollapse={() =>
          setSidebarCollapsed((prev) => !prev)
        }
        onCloseMobile={() =>
          setMobileMenuOpen(false)
        }
        onNewChat={resetChat}
        chatSessions={chatSessions}
        activeSessionId={sessionId}
        historyError={historyError}
        onOpenChat={handleOpenChat}
        onDeleteChat={handleDeleteChat}
      />


      <main className="main-area">

        {/* Topbar */}

        <header className="topbar">

          <div className="topbar-left">

            <button
              type="button"
              className="icon-btn mobile-menu-btn"
              onClick={() =>
                setMobileMenuOpen(true)
              }
              aria-label="Open navigation menu"
              aria-expanded={mobileMenuOpen}
              aria-controls="smartstay-sidebar"
            >
              <Menu
                size={20}
                strokeWidth={1.9}
              />
            </button>

            <div className="topbar-title">

              <span
                className="status-dot"
                aria-hidden="true"
              />

              <span>
                SmartStay AI · Hotel Concierge
              </span>

            </div>

          </div>

          <button
            type="button"
            className="icon-btn topbar-new-chat"
            onClick={resetChat}
            disabled={isBusy}
            aria-label="New Chat"
            title="New Chat"
          >
            <SquarePen
              size={18}
              strokeWidth={1.9}
            />
          </button>

        </header>


        {!hasConversation ? (

          /* Welcome screen */

          <section
            className="welcome-stage"
            aria-label="Welcome"
          >

            <div className="welcome-inner">

              <h1 className="welcome-heading">
                How can I help with your stay?
              </h1>

              <br />
              <br />

              <div className="welcome-composer-wrap">

                <Composer
                  value={input}
                  onChange={setInput}
                  onSubmit={() => handleSend()}
                  loading={isBusy}
                  placeholder="Ask anything about your stay..."
                />

              </div>


              {/* Suggestion cards */}

              <div className="suggestion-grid">

                {suggestions.map((item) => {
                  const Icon = item.icon;

                  return (
                    <button
                      key={item.id}
                      type="button"
                      className="suggestion-card"
                      onClick={() =>
                        handleSend(item.prompt)
                      }
                      disabled={isBusy}
                    >

                      <span
                        className="suggestion-icon"
                        aria-hidden="true"
                      >
                        <Icon
                          size={18}
                          strokeWidth={1.85}
                        />
                      </span>

                      <span className="suggestion-copy">

                        <span className="suggestion-title">
                          {item.title}
                        </span>

                        <span className="suggestion-subtitle">
                          {item.subtitle}
                        </span>

                      </span>

                    </button>
                  );
                })}

              </div>

            </div>

          </section>

        ) : (

          /* Active conversation */

          <>

            <div
              className="chat-scroll"
              aria-live="polite"
            >

              <div className="message-thread">

                {messages.map((message, index) => (

                  <MessageItem
                    key={`${sessionId}-${index}`}
                    message={message}
                    isLastMessage={
                      index === messages.length - 1
                    }
                    loading={isBusy}
                    onConfirm={() =>
                      handleSend("Confirm")
                    }
                    onCancel={() =>
                      handleSend("Cancel")
                    }
                  />

                ))}


                {/* AI thinking indicator */}

                {loading && (

                  <div className="message-row assistant">

                    <div className="assistant-turn">

                      <div
                        className="assistant-avatar"
                        aria-hidden="true"
                      >
                        <Hotel
                          size={15}
                          strokeWidth={2}
                        />
                      </div>

                      <div className="thinking-indicator">

                        <span
                          className="thinking-dots"
                          aria-hidden="true"
                        >
                          <span />
                          <span />
                          <span />
                        </span>

                        <span>
                          SmartStay AI is thinking...
                        </span>

                      </div>

                    </div>

                  </div>

                )}

                <div ref={bottomRef} />

              </div>

            </div>


            {/* Bottom message composer */}

            <div className="composer-dock">

              <Composer
                value={input}
                onChange={setInput}
                onSubmit={() => handleSend()}
                loading={isBusy}
                placeholder="Reply to SmartStay AI..."
                showDisclaimer
              />

            </div>

          </>

        )}

      </main>

    </div>
  );
}

export default App;