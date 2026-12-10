import { useEffect, useRef, useState } from "react";
import {
  Hotel,
  BedDouble,
  CheckCircle2,
  FileText,
  Copy,
  Check,
  Users,
  Calculator,
} from "lucide-react";

const formatPrice = (price) =>
  Number(price).toLocaleString("en-IN", {
    style: "currency",
    currency: "INR",
  });

export default function MessageItem({
  message,
  isLastMessage,
  loading,
  onConfirm,
  onCancel,
}) {
  const [copied, setCopied] = useState(false);
  const copyTimerRef = useRef(null);

  useEffect(() => {
    return () => {
      if (copyTimerRef.current) {
        clearTimeout(copyTimerRef.current);
      }
    };
  }, []);

  if (message.role === "user") {
    return (
      <div className="message-row user">
        <div className="user-bubble">{message.content}</div>
      </div>
    );
  }

  const handleCopy = async () => {
    if (!message.content) return;

    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(message.content);
      } else {
        const helper = document.createElement("textarea");
        helper.value = message.content;
        helper.setAttribute("readonly", "");
        helper.style.position = "fixed";
        helper.style.opacity = "0";
        document.body.appendChild(helper);
        helper.select();
        document.execCommand("copy");
        document.body.removeChild(helper);
      }

      setCopied(true);
      if (copyTimerRef.current) {
        clearTimeout(copyTimerRef.current);
      }
      copyTimerRef.current = setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error("Copy failed:", error);
    }
  };

  const renderStructuredData = () => {
    const data = message.data;
    if (!data) return null;

    if (message.intent === "cost_estimation" && data.available) {
      return (
        <div className="data-card">
          <div className="data-card-header">
            <span className="data-card-eyebrow">
              <Calculator size={14} strokeWidth={2} aria-hidden="true" />
              Stay Cost Estimate
            </span>
            {data.check_in && data.check_out && (
              <span className="data-card-meta">
                {data.check_in} → {data.check_out}
              </span>
            )}
          </div>

          <div>
            <h2 className="estimate-total">
              {formatPrice(data.estimated_total)}
            </h2>
            <p className="estimate-room">{data.room_type}</p>
          </div>

          <div className="data-rows">
            <div className="data-row">
              <span>Price per night</span>
              <strong>{formatPrice(data.price_per_night)}</strong>
            </div>
            <div className="data-row">
              <span>Nights</span>
              <strong>{data.nights}</strong>
            </div>
            {data.guests != null && (
              <div className="data-row">
                <span>Guests</span>
                <strong>{data.guests}</strong>
              </div>
            )}
          </div>

          <span className="data-footnote">
            Excludes taxes and additional services.
          </span>
        </div>
      );
    }

    if (message.intent === "room_availability" && data.available) {
      return (
        <div className="room-grid">
          {data.rooms?.map((room) => (
            <div className="room-card" key={room.room_number}>
              <div className="room-card-top">
                <span className="room-icon-badge" aria-hidden="true">
                  <BedDouble size={17} strokeWidth={1.9} />
                </span>
                <span className="room-number-tag">
                  Room {room.room_number}
                </span>
              </div>

              <h3 className="room-card-title">{room.room_type}</h3>

              <div className="room-card-capacity">
                <Users size={14} strokeWidth={1.9} aria-hidden="true" />
                <span>Up to {room.capacity} guests</span>
              </div>

              <div className="room-card-price">
                <strong>{formatPrice(room.price_per_night)}</strong>
                <span>/ night</span>
              </div>
            </div>
          ))}
        </div>
      );
    }

    if (data.tracking_id) {
      const normalizedStatus = String(data.status || "").toLowerCase();
      const isPending = normalizedStatus.includes("pending");

      return (
        <div className="data-card">
          <div className="data-card-header">
            <span className="data-card-eyebrow">
              <CheckCircle2 size={14} strokeWidth={2} aria-hidden="true" />
              Service Request
            </span>
            <span className={`status-pill ${isPending ? "is-pending" : ""}`}>
              {data.status}
            </span>
          </div>

          <div className="data-rows">
            <div className="data-row">
              <span>Tracking ID</span>
              <strong>{data.tracking_id}</strong>
            </div>
            {data.room_number && (
              <div className="data-row">
                <span>Room</span>
                <strong>Room {data.room_number}</strong>
              </div>
            )}
          </div>
        </div>
      );
    }

    return null;
  };

  return (
    <div className="message-row assistant">
      <div className="assistant-turn">
        <div className="assistant-avatar" aria-hidden="true">
          <Hotel size={15} strokeWidth={2} />
        </div>

        <div className="assistant-body">
          <p
            className={`assistant-text ${
              message.isError ? "is-error" : ""
            }`}
          >
            {message.content}
          </p>

          {renderStructuredData()}

          {message.sources?.length > 0 && (
            <div className="sources-block">
              <span className="sources-heading">Sources</span>
              <div className="sources-list">
                {message.sources.map((source, idx) => (
                  <span className="source-chip" key={`${source}-${idx}`}>
                    <FileText size={13} strokeWidth={1.9} aria-hidden="true" />
                    <span>{source}</span>
                  </span>
                ))}
              </div>
            </div>
          )}

          {message.requiresConfirmation && isLastMessage && !loading && (
            <div className="confirmation-actions">
              <button
                type="button"
                className="btn-primary"
                onClick={onConfirm}
              >
                Confirm request
              </button>
              <button
                type="button"
                className="btn-secondary"
                onClick={onCancel}
              >
                Cancel
              </button>
            </div>
          )}

          {!message.isError && message.content && (
            <div className="message-actions">
              <button
                type="button"
                className={`copy-btn ${copied ? "is-copied" : ""}`}
                onClick={handleCopy}
                aria-label={copied ? "Copied response" : "Copy response"}
              >
                {copied ? (
                  <>
                    <Check size={13} strokeWidth={2.2} aria-hidden="true" />
                    <span>Copied</span>
                  </>
                ) : (
                  <>
                    <Copy size={13} strokeWidth={1.9} aria-hidden="true" />
                    <span>Copy</span>
                  </>
                )}
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
