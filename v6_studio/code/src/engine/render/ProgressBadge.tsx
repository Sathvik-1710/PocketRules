import React from 'react';

export type ProgressBadgeTone = 'neutral' | 'warn' | 'good';

export type ProgressBadgeItem = {
  start: number;
  end: number;
  label: string;
  tone?: ProgressBadgeTone;
};

const TONE_STYLE: Record<ProgressBadgeTone, {bg: string; border: string; fg: string}> = {
  neutral: {bg: 'rgba(20, 26, 38, 0.84)', border: '#6e84a3', fg: '#d6d2c8'},
  warn: {bg: 'rgba(54, 18, 16, 0.88)', border: '#d45a3a', fg: '#f0cbb8'},
  good: {bg: 'rgba(18, 44, 30, 0.88)', border: '#46a874', fg: '#cde8d6'},
};

/**
 * Compact SafeZone-aware top-left badge (top 12%, left 6%) for time/stakes progression
 * such as "DAY 30", "MONTH 5", or "10x PENALTY", clearing YouTube/Reels top 10% and right 15%.
 */
export const ProgressBadge: React.FC<{
  f: number;
  width: number;
  height: number;
  badges?: ProgressBadgeItem[];
}> = ({f, width, height, badges}) => {
  if (!badges || badges.length === 0) return null;
  const t = f / 30;
  const active = badges.find((b) => t >= b.start && t <= b.end);
  if (!active || !active.label) return null;

  const k = width / 1080;
  const tone = TONE_STYLE[active.tone ?? 'neutral'] ?? TONE_STYLE.neutral;

  return (
    <div
      style={{
        position: 'absolute',
        top: Math.round(height * 0.12),
        left: Math.round(width * 0.06),
        maxWidth: Math.round(width * 0.72),
        padding: `${Math.round(12 * k)}px ${Math.round(22 * k)}px`,
        borderRadius: Math.round(10 * k),
        backgroundColor: tone.bg,
        border: `${Math.max(2, Math.round(3 * k))}px solid ${tone.border}`,
        color: tone.fg,
        fontFamily: '"Archivo Black", Impact, sans-serif',
        fontSize: Math.round(32 * k),
        letterSpacing: 1.1 * k,
        lineHeight: 1.15,
        textTransform: 'uppercase',
        boxShadow: `0 ${Math.round(6 * k)}px ${Math.round(14 * k)}px rgba(0, 0, 0, 0.55)`,
        pointerEvents: 'none',
      }}
    >
      {active.label}
    </div>
  );
};
