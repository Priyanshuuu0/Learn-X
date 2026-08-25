import React from 'react';

export const Card = ({
  children,
  className = '',
  title,
  subtitle,
  action,
  headerClassName = '',
  bodyClassName = '',
  ...props
}) => {
  return (
    <div
      className={`glass-panel rounded-2xl overflow-hidden shadow-xl border border-slate-800/80 transition-all ${className}`}
      {...props}
    >
      {(title || action) && (
        <div className={`p-5 border-b border-slate-800/80 flex items-center justify-between ${headerClassName}`}>
          <div>
            {title && <h3 className="text-lg font-bold text-slate-100 tracking-tight">{title}</h3>}
            {subtitle && <p className="text-xs text-slate-400 mt-0.5">{subtitle}</p>}
          </div>
          {action && <div>{action}</div>}
        </div>
      )}
      <div className={`p-5 ${bodyClassName}`}>{children}</div>
    </div>
  );
};
