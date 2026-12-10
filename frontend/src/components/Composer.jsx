import { useId, useRef } from "react";
import { ArrowUp } from "lucide-react";

export default function Composer({
  value,
  onChange,
  onSubmit,
  loading,
  placeholder = "Ask anything about your stay...",
  showDisclaimer = false,
}) {
  const inputId = useId();
  const formRef = useRef(null);

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();

      if (event.isComposing || event.keyCode === 229) {
        return;
      }

      if (!loading && value.trim()) {
        formRef.current?.requestSubmit();
      }
    }
  };

  return (
    <div className="composer-dock-inner">
      <form
        ref={formRef}
        className="composer-form"
        onSubmit={(event) => {
          event.preventDefault();
          onSubmit();
        }}
      >
        <label htmlFor={inputId} className="visually-hidden">
          Message SmartStay AI
        </label>

        <div className="composer-input-wrap" data-replicated-value={value}>
          <textarea
            id={inputId}
            className="composer-textarea"
            rows={1}
            value={value}
            onChange={(event) => onChange(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={loading}
            maxLength={2000}
          />
        </div>

        <button
          type="submit"
          className="send-btn"
          disabled={loading || !value.trim()}
          aria-label="Send message"
          title="Send message"
        >
          <ArrowUp size={18} strokeWidth={2.2} aria-hidden="true" />
        </button>
      </form>

      {showDisclaimer && (
        <p className="composer-disclaimer">
          SmartStay AI demonstration · No real hotel bookings
        </p>
      )}
    </div>
  );
}
