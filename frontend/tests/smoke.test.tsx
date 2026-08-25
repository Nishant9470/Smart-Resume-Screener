import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { App } from '../src/main';
describe('frontend setup', () => it('renders the decision-support notice', () => { render(<App />); expect(screen.getByText(/Never an automated hiring/i)).toBeTruthy(); }));
