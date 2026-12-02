import BreakpointsProvider from 'providers/useBreakpoints';
// @ts-ignore: module resolution for 'react' may fail in some environments
import React from 'react';
import { createRoot } from 'react-dom/client';
// @ts-ignore: module resolution for 'react-router-dom' may fail in some environments
import { RouterProvider } from 'react-router-dom';
import router from 'routes/router';
import './index.css';

const container = document.getElementById('root');
const root = createRoot(container!);

root.render(
  React.createElement(
    React.StrictMode,
    null,
    React.createElement(
      BreakpointsProvider,
      null,
      React.createElement(RouterProvider, { router }),
    ),
  ),
);
