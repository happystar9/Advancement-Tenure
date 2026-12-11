function TaskPlaceholder({
  title,
  description,
}) {
  return (
    <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
      <h2 className="text-sm font-medium text-badger-800">
        {title}
      </h2>

      <p className="mt-0.5 text-xs text-gray-500">
        {description}
      </p>
    </section>
  );
}

export default TaskPlaceholder
