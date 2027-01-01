/**
 * Hidden books (GLOSSARY.md): books in the project that a build leaves out unless it asks for them.
 * The build setting VITE_INCLUDE_BOOKS lists the ones to include; vite.config.ts and src/config.ts
 * read it, and everything else is given the books left out.
 */
export const HIDDEN_BOOKS: readonly string[] = ['JHN'];

/** Codes of the books a build leaves out (`JHN`). Pass it to the content and map rules. */
export type LeftOutBooks = ReadonlySet<string>;

export const NO_BOOKS: LeftOutBooks = new Set();

/**
 * The hidden books left out by a build whose setting is `include`: book codes separated by commas,
 * or nothing. Throws on a name that is not a hidden book, rather than quietly leaving a book out.
 */
export function leftOutBooks(include: string | undefined): LeftOutBooks {
  const wanted = (include ?? '')
    .split(',')
    .map((code) => code.trim())
    .filter(Boolean);
  const unknown = wanted.filter((code) => !HIDDEN_BOOKS.includes(code));
  if (unknown.length > 0)
    throw new Error(
      `VITE_INCLUDE_BOOKS: ${unknown.join(', ')} is not a hidden book (${HIDDEN_BOOKS.join(', ')})`,
    );
  return new Set(HIDDEN_BOOKS.filter((code) => !wanted.includes(code)));
}
