import dueUrgency, { dueStampShortText, dueStampText } from "../../lib/fet-forms/due-urgency.js";

const BASE_CLASS = "w-fit rounded-full font-medium";

const SIZE_CLASSES = {
  sm: "px-2 py-0.5 text-[11px]",
  md: "px-2.5 py-0.5 text-xs",
};

// Overdue pulses its border; with reduced motion it keeps a still red ring instead.
const LEVEL_CLASSES = {
  done: "bg-green-50 text-green-800 ring-1 ring-green-200",
  later: "bg-badger-50 text-badger-700 ring-1 ring-badger-200",
  soon: "bg-badger-50 font-bold text-badger-700 ring-1 ring-badger-200",
  close: "bg-yellow-100 text-yellow-900 ring-1 ring-yellow-300",
  due: "bg-red-600 font-semibold text-white ring-2 ring-red-300",
  overdue: "bg-red-600 font-semibold text-white ring-2 ring-red-300 animate-due-pulse motion-reduce:animate-none",
};

function DueStamp({
  value,
  label = "",
  isDone = false,
  isExtended = false,
  isOverdue = false,
  size = "md",
  isCompact = false,
  as: Tag = "p",
  className = "",
}) {
  const { level } = dueUrgency(value, isDone, isOverdue);

  if (level === "none") {
    return null;
  }

  const classes = [BASE_CLASS, SIZE_CLASSES[size] ?? SIZE_CLASSES.md, LEVEL_CLASSES[level], className];

  const fullText = dueStampText(value, { label, isDone, isExtended, isOverdue });

  return (
    <Tag className={classes.filter(Boolean).join(" ")} title={isCompact ? fullText : undefined}>
      {isCompact ? dueStampShortText(value, isDone, isOverdue) : fullText}
    </Tag>
  );
}

export default DueStamp;
