// Label + input/select/textarea + error message. Use as="select" or as="textarea" when needed.
export default function FormField({ label, name, error, as: Tag = 'input', children, ...props }) {
  return (
    <div className="field">
      <label htmlFor={name}>{label}</label>
      <Tag
        id={name}
        name={name}
        aria-invalid={error ? 'true' : 'false'}
        aria-describedby={error ? `${name}-error` : undefined}
        {...props}
      >
        {children}
      </Tag>
      {error && (
        <p className="field-error" id={`${name}-error`} role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
