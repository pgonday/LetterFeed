import nextJest from 'next/jest.js';

const createJestConfig = nextJest({
  dir: './',
});

const customJestConfig = {
  setupFilesAfterEnv: ['<rootDir>/jest.setup.js'],
  testEnvironment: 'jest-environment-jsdom',
  moduleNameMapper: {
    '^@/(.*)$': '<rootDir>/src/$1',
  },
};

// Set after next/jest, which would otherwise ignore all of node_modules.
// TanStack Table only ships ES modules, so Jest has to transform it.
const jestConfig = async () => ({
  ...(await createJestConfig(customJestConfig)()),
  transformIgnorePatterns: ['/node_modules/(?!@tanstack/)', '^.+\\.module\\.(css|sass|scss)$'],
});

export default jestConfig;
