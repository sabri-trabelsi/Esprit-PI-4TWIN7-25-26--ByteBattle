import '@testing-library/jest-dom/vitest';
import React from 'react';

// Some components are compiled with the classic JSX runtime and require global React in tests.
(globalThis as any).React = React;