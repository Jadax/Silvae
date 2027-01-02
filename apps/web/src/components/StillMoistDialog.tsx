import { useEffect, useState } from "react";
import { applyStillMoist } from "../lib/care";
import type { PlantRow } from "../lib/db";

const QUICK_DAYS = [
  { label: "Tomorrow", days: 1 },
  { label: "In 2 days", days: 2 },
  { label: "In 3 days", days: 3 },
  { label: "In 5 days", days: 5 },
];

function dateInputValue(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function dateAtTime(value: string, now: Date): Date | undefined {
  const parts = value.split("-").map(Number);
  if (parts.length !== 3 || parts.some((part) => !Number.isFinite(part))) return undefined;
  const [year, month, day] = parts;
  return new Date(year, month - 1, day, now.getHours(), now.getMinutes(), 0, 0);
}

export function StillMoistDialog({
  plant,
  referenceAt,
  saving = false,
  onCancel,
  onConfirm,
}: {
  plant: PlantRow;
  referenceAt?: Date;
  saving?: boolean;
  onCancel: () => void;
  onConfirm: (nextCheckAt: string) => void;
}) {
  const [now] = useState(() => referenceAt ?? new Date());
  const defaultNext = new Date(applyStillMoist(plant, now).nextWaterAt ?? now.getTime());
  const [when, setWhen] = useState(() => dateInputValue(defaultNext));
  const [error, setError] = useState<string | null>(null);
  const minDate = dateInputValue(new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1));

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") onCancel();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onCancel]);

  const pickInDays = (days: number) => {
    setError(null);
    setWhen(dateInputValue(new Date(now.getFullYear(), now.getMonth(), now.getDate() + days)));
  };

  const confirm = () => {
    if (!when || when < minDate) {
      setError("Pick tomorrow or a later day.");
      return;
    }
    const next = dateAtTime(when, now);
    if (!next) {
      setError("Pick a valid day.");
      return;
    }
    onConfirm(next.toISOString());
  };

  return (
    <div className="still-moist-backdrop" role="presentation" onClick={onCancel}>
      <div
        className="still-moist-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="still-moist-title"
        onClick={(event) => event.stopPropagation()}
      >
        <div>
          <span className="eyebrow">Soil check</span>
          <h2 id="still-moist-title">Still moist</h2>
        </div>
        <p className="muted">
          We'll log a check, not a watering. When should we remind you to check {plant.name}'s soil again?
        </p>
        <div className="chip-row" role="group" aria-label="Quick check days">
          {QUICK_DAYS.map((option) => {
            const value = dateInputValue(new Date(now.getFullYear(), now.getMonth(), now.getDate() + option.days));
            return (
              <button
                key={option.days}
                type="button"
                className={`chip ${when === value ? "selected" : ""}`}
                aria-pressed={when === value}
                onClick={() => pickInDays(option.days)}
              >
                {option.label}
              </button>
            );
          })}
        </div>
        <label className="still-moist-date">
          Or pick a date
          <input
            type="date"
            value={when}
            min={minDate}
            onChange={(event) => {
              setError(null);
              setWhen(event.target.value);
            }}
          />
        </label>
        {error && <p className="form-error" role="alert">{error}</p>}
        <div className="still-moist-actions">
          <button type="button" className="btn secondary" onClick={onCancel} disabled={saving}>
            Cancel
          </button>
          <button type="button" className="btn" onClick={confirm} disabled={saving}>
            {saving ? "Saving..." : "Set check reminder"}
          </button>
        </div>
      </div>
    </div>
  );
}
