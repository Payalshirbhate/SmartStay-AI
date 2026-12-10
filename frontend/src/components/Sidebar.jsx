import { useEffect } from "react";

import {
  Hotel,
  SquarePen,
  MessageSquare,
  Trash2,
  PanelLeftClose,
  PanelLeftOpen,
  X,
} from "lucide-react";

export default function Sidebar({
  collapsed,
  mobileOpen,
  loading,
  onToggleCollapse,
  onCloseMobile,
  onNewChat,
  chatSessions = [],
  activeSessionId,
  historyError,
  onOpenChat,
  onDeleteChat,
}) {
  useEffect(() => {
    if (!mobileOpen) return undefined;

    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        onCloseMobile();
      }
    };

    document.addEventListener(
      "keydown",
      handleKeyDown
    );

    return () =>
      document.removeEventListener(
        "keydown",
        handleKeyDown
      );
  }, [mobileOpen, onCloseMobile]);

  const handleNewChatClick = () => {
    onNewChat();
    onCloseMobile();
  };

  return (
    <>
      <div
        className={`sidebar-backdrop ${
          mobileOpen ? "is-open" : ""
        }`}
        onClick={onCloseMobile}
        aria-hidden="true"
      />

      <aside
        id="smartstay-sidebar"
        className={`sidebar ${
          collapsed ? "is-collapsed" : ""
        } ${
          mobileOpen ? "is-mobile-open" : ""
        }`}
        aria-label="Workspace navigation"
      >
        <div className="sidebar-header">
          <div className="sidebar-brand">
            <div
              className="brand-mark"
              aria-hidden="true"
            >
              <Hotel size={17} strokeWidth={2} />
            </div>

            <div className="brand-text">
              <span className="brand-name">
                SmartStay AI
              </span>

              <span className="brand-subtitle">
                Guest Concierge
              </span>
            </div>
          </div>

          <button
            type="button"
            className="icon-btn sidebar-collapse-desktop"
            onClick={onToggleCollapse}
            aria-label={
              collapsed
                ? "Expand sidebar"
                : "Collapse sidebar"
            }
            aria-expanded={!collapsed}
            aria-controls="smartstay-sidebar"
            title={
              collapsed
                ? "Expand sidebar"
                : "Collapse sidebar"
            }
          >
            {collapsed ? (
              <PanelLeftOpen
                size={18}
                strokeWidth={1.9}
              />
            ) : (
              <PanelLeftClose
                size={18}
                strokeWidth={1.9}
              />
            )}
          </button>

          <button
            type="button"
            className="icon-btn sidebar-close-mobile"
            onClick={onCloseMobile}
            aria-label="Close navigation menu"
          >
            <X size={18} strokeWidth={1.9} />
          </button>
        </div>

        <button
          type="button"
          className="new-chat-btn"
          onClick={handleNewChatClick}
          disabled={loading}
          title="New Chat"
          aria-label="New Chat"
        >
          <SquarePen
            size={17}
            strokeWidth={1.9}
            aria-hidden="true"
          />

          <span className="nav-label">
            New Chat
          </span>
        </button>

        <nav
          className="sidebar-section"
          aria-label="Chat history"
        >
          <div className="sidebar-section-label">
            Chat History
          </div>

          {historyError && (
            <p className="history-error">
              {historyError}
            </p>
          )}

          {chatSessions.length === 0 &&
            !historyError && (
              <p className="history-empty">
                No previous conversations.
              </p>
            )}

          <ul className="chat-history-list">
            {chatSessions.map((chat) => (
              <li
                key={chat.id}
                className={`history-item ${
                  activeSessionId === chat.id
                    ? "is-active"
                    : ""
                }`}
              >
                <button
                  type="button"
                  className="history-open-btn"
                  onClick={() => onOpenChat(chat.id)}
                  disabled={loading}
                  title={chat.title}
                  aria-label={chat.title}
                  aria-current={
                    activeSessionId === chat.id
                      ? "true"
                      : undefined
                  }
                >
                  <MessageSquare
                    size={15}
                    strokeWidth={1.8}
                  />

                  <span className="history-title">
                    {chat.title}
                  </span>
                </button>

                <button
                  type="button"
                  className="history-delete-btn"
                  onClick={() => onDeleteChat(chat.id)}
                  disabled={loading}
                  title="Delete conversation"
                  aria-label={`Delete ${chat.title}`}
                >
                  <Trash2
                    size={15}
                    strokeWidth={1.8}
                  />
                </button>
              </li>
            ))}
          </ul>
        </nav>
      </aside>
    </>
  );
}