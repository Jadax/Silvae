import {
  addDays,
  feedingAdvice,
  nextFertilizeAt,
  nextWaterAt,
  type CareEventType,
  type Env,
  type FeedingAdvice,
  type Season,
  type Species,
  type Weather,
} from "@silvae/core";
import type { CareEventRow, MyFertilizer, PlantRow } from "./db";
import { currentSeason } from "./weather";

export const DAY = 86_400_000;

/** Weather → per-plant environment. Outdoor plants get live weather; indoor
 *  plants get it moderated to typical indoor conditions (heating/AC). */
export function envForPlant(w: Weather, locationType: PlantRow["locationType"], lat?: number): Env {
  const outdoor = locationType === "outdoor";
  return {
    tempC: outdoor ? w.tempC : Math.min(28, Math.max(15, w.tempC)),
    rh: outdoor ? w.rh : Math.min(70, Math.max(30, w.rh)),
    uvIndex: outdoor ? w.uvIndex : Math.min(3, w.uvIndex),
    season: currentSeason(lat),
    daylightH: w.daylightHours,
    cloudCover: w.cloudCover,
    precipitationMm: w.precipitationMm,
  };
}

/** When a care action of this type last happened (events may arrive in any order). */
export function lastDone(events: CareEventRow[], type: CareEventType): Date | undefined {
  let latest: string | undefined;
  for (const e of events) if (e.type === type && (!latest || e.at > latest)) latest = e.at;
  return latest ? new Date(latest) : undefined;
}

/** The watering the schedule counts from: the latest logged one, else when the plant was added. */
export function lastWateredAt(plant: PlantRow, events: CareEventRow[]): Date {
  return lastDone(events, "water") ?? (plant.plantedAt ? new Date(plant.plantedAt) : new Date());
}

export interface Schedule {
  nextAt: Date;
  intervalDays: number;
  modifiers: { name: string; delta: number }[];
}

/** Watering schedule for a plant in its real environment, counted from `lastWaterAt`. */
export function computeSchedule(
  plant: PlantRow,
  species: Species | undefined,
  env: Env | undefined,
  lastWaterAt: Date,
): Schedule | undefined {
  if (!species || !env) return undefined;
  const res = nextWaterAt({
    species,
    plant: {
      potType: plant.potType,
      potSizeCm: plant.potSizeCm,
      soilType: plant.soilType,
      locationType: plant.locationType,
    },
    env,
    last: lastWaterAt,
    isOutdoor: plant.locationType === "outdoor",
  });
  return { nextAt: res.nextAt, intervalDays: res.intervalDays, modifiers: res.modifiers };
}

/**
 * The stored `nextWaterAt` is what Home and reminders use. Re-derive it from
 * the care history whenever waterings are logged, backdated or deleted, so it
 * always counts from the latest real watering. A "still moist" check counts
 * too: if the plant was due or overdue, the next check is tomorrow; if it was
 * already planned for later, the next watering moves back by one day.
 */
export function rescheduleWater(
  plant: PlantRow,
  species: Species | undefined,
  env: Env | undefined,
  events: CareEventRow[],
): PlantRow {
  const lastWater = lastDone(events, "water");
  const lastCheckEvent = events
    .filter((event) => event.type === "moist_check")
    .sort((a, b) => new Date(b.at).getTime() - new Date(a.at).getTime())[0];
  const lastCheck = lastCheckEvent ? new Date(lastCheckEvent.at) : undefined;
  const last = lastWater ?? (plant.plantedAt ? new Date(plant.plantedAt) : new Date());
  const schedule = computeSchedule(plant, species, env, last);
  const nextAt = schedule?.nextAt ?? addDays(last, species?.ideal.waterIntervalDays ?? 7);
  if (lastCheck && (!lastWater || lastCheck.getTime() > lastWater.getTime())) {
    const chosen = lastCheckEvent?.nextCheckAt ? new Date(lastCheckEvent.nextCheckAt) : undefined;
    const next = chosen && !Number.isNaN(chosen.getTime()) ? chosen : nextCheckAfterMoist(nextAt, lastCheck);
    return { ...plant, nextWaterAt: next.toISOString() };
  }
  return { ...plant, nextWaterAt: nextAt.toISOString() };
}

/**
 * One more day: a "Still moist" check moves the next watering to the day after
 * whichever is later, the check itself or the date already planned. So a plant
 * due today is checked again tomorrow, and one due in 2 days moves to 3 days,
 * never earlier.
 */
function nextCheckAfterMoist(scheduledAt: Date, checkedAt: Date): Date {
  const later = scheduledAt.getTime() > checkedAt.getTime() ? scheduledAt : checkedAt;
  return addDays(later, 1);
}

/**
 * "Still moist": the soil was checked today and is still damp. That is a check,
 * not a watering, so the check is logged as its own care event (`moist_check`).
 * If the grower picked a check day, use it. Otherwise give the next watering one
 * more day: for a plant due today that means tomorrow; for one planned for later
 * it moves back one day instead of jumping forward to tomorrow.
 */
export function applyStillMoist(row: PlantRow, now: Date = new Date(), nextCheckAt?: string | Date): PlantRow {
  const chosen = nextCheckAt ? new Date(nextCheckAt) : undefined;
  if (chosen && !Number.isNaN(chosen.getTime())) {
    return { ...row, nextWaterAt: chosen.toISOString() };
  }
  const scheduled = row.nextWaterAt ? new Date(row.nextWaterAt) : now;
  const planned = Number.isNaN(scheduled.getTime()) ? now : scheduled;
  return { ...row, nextWaterAt: nextCheckAfterMoist(planned, now).toISOString() };
}

/** True when a timestamp falls on today's local calendar day. */
export function isToday(value: string | Date | undefined, now: Date = new Date()): boolean {
  if (!value) return false;
  const d = new Date(value);
  return d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth() && d.getDate() === now.getDate();
}

/**
 * The small line on a garden card after care was logged today, so two pots of
 * the same plant never blur together: "Watered today" on one, "Checked today,
 * still damp" on the other.
 */
export function todayCareNote(
  care: { waterAt?: string; checkAt?: string; glass?: boolean },
  now: Date = new Date(),
): string | undefined {
  const water = care.waterAt && isToday(care.waterAt, now) ? new Date(care.waterAt).getTime() : 0;
  const check = care.checkAt && isToday(care.checkAt, now) ? new Date(care.checkAt).getTime() : 0;
  if (!water && !check) return undefined;
  if (water >= check) return care.glass ? "Refreshed today" : "Watered today";
  return "Checked today, still damp";
}

export type WaterTone = "neutral" | "due" | "soon" | "happy";

/** Calendar days from today until `date` (0 = today, negative = overdue). */
export function daysFromToday(date: Date): number {
  const start = new Date();
  start.setHours(0, 0, 0, 0);
  const target = new Date(date);
  target.setHours(0, 0, 0, 0);
  return Math.round((target.getTime() - start.getTime()) / DAY);
}

export function potLabel(type: PlantRow["potType"]): string {
  return ({ plastic: "Plastic", terracotta: "Terracotta", ceramic: "Glazed ceramic", "self-watering": "Self-watering", glass: "Glass of water (no soil)" })[type];
}

/** "Water" for potted plants, "Refresh water" for plants growing in a glass of water. */
export function waterVerb(plant: Pick<PlantRow, "potType">): string {
  return plant.potType === "glass" ? "Refresh water" : "Water";
}

export type NextAction = "water" | "check";

/** After a "Still moist" check, the next reminder is a soil check, not a watering. */
export function nextActionFor(waterAt?: string, checkAt?: string): NextAction {
  if (!checkAt) return "water";
  if (!waterAt) return "check";
  return new Date(checkAt).getTime() > new Date(waterAt).getTime() ? "check" : "water";
}

/** Friendly "water today / tomorrow / in N days" or "check soil ..." label shared by Home and PlantDetail. */
export function waterStatusLabel(
  nextWaterAt: string | Date | undefined,
  verb = "Water",
  action: NextAction = "water",
): { label: string; tone: WaterTone; days?: number } {
  if (!nextWaterAt) return { label: "Schedule pending", tone: "neutral" };
  const days = daysFromToday(new Date(nextWaterAt));
  const labelVerb = action === "check" ? "Check soil" : verb;
  if (days < 0) return { label: `${labelVerb} today (${-days} day${days === -1 ? "" : "s"} late)`, tone: "due", days };
  if (days === 0) return { label: `${labelVerb} today`, tone: "due", days };
  if (days === 1) return { label: `${labelVerb} tomorrow`, tone: "soon", days };
  return { label: `${labelVerb} in ${days} days`, tone: "happy", days };
}

/** Plain-language reasons behind the watering interval (keys come from the core engine). */
export const MODIFIER_LABELS: Record<string, string> = {
  highLight: "Bright light dries it faster",
  lowLight: "Low light slows drying",
  terracottaPot: "Terracotta wicks water away",
  selfWateringPot: "Self-watering pot holds a reserve",
  wellDrainingSoil: "Well-draining soil dries faster",
  retentiveSoil: "Moisture-holding soil stays wet longer",
  smallPot: "Small pot dries out quickly",
  smallishPot: "Smaller pot dries a bit faster",
  largePot: "Large pot holds more water",
  veryLargePot: "Very large pot stays moist for longer",
  heat: "Hot weather",
  warm: "Warm weather",
  cold: "Cool weather slows drying",
  lowHumidity: "Dry air",
  highHumidity: "Humid air",
  strongSun: "Strong sun",
  fastGrowth: "Growing fast this season",
  outdoorDormant: "Outdoors and resting for winter",
  outdoorCool: "Outdoors in cool weather",
};

export interface FeedingPlan {
  advice: FeedingAdvice;
  /** When feeding is next due; null if it has never been fed. */
  nextAt: Date | null;
  lastFedAt: Date | null;
  /** True when it's the growing season and a feed is due (or has never happened). */
  due: boolean;
  /** "Mix 1 ml of Seagro into 500 ml of water" when the person has told us their fertiliser. */
  mix?: string;
}

/** How much of the person's own fertiliser to use for one feed of this plant. */
export function fertilizerMix(fertilizer: MyFertilizer, advice: FeedingAdvice): string {
  // Houseplants are easy to over-feed: light feeders and the resting season get half strength.
  const strength = advice.strength === "gentle" || !advice.growingSeason ? 0.5 : 1;
  const amount = (fertilizer.dosePerLiter * strength * advice.doseMl) / 1000;
  const rounded = amount >= 2 ? Math.round(amount * 2) / 2 : Math.round(amount * 10) / 10;
  const strengthNote = strength < 1 ? " (half the label strength)" : "";
  return `Mix ${Math.max(rounded, 0.1)} ${fertilizer.unit} of ${fertilizer.name} into ${advice.doseMl} ml of water${strengthNote}.`;
}

/** Fertiliser plan for a plant: interval, dose, next due date and whether it's due now. */
export function feedingPlan(
  plant: PlantRow,
  species: Species | undefined,
  events: CareEventRow[],
  season: Season,
  fertilizer?: MyFertilizer,
): FeedingPlan | undefined {
  if (!species || plant.potType === "glass") return undefined;
  const advice = feedingAdvice({ species, season, potSizeCm: plant.potSizeCm });
  const lastFedAt = lastDone(events, "fertilize") ?? null;
  const nextAt = lastFedAt ? nextFertilizeAt(species, lastFedAt, season) : null;
  const due = advice.growingSeason && (!nextAt || daysFromToday(nextAt) <= 0);
  return { advice, lastFedAt, nextAt, due, ...(fertilizer ? { mix: fertilizerMix(fertilizer, advice) } : {}) };
}
