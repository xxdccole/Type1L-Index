declare module "grok/canvas" {
  export const Page: any, Section: any, Text: any, Callout: any, Rows: any, LinkCards: any, Table: any, TableOfContents: any, Select: any;
  export function useState<T>(init: T): [T, (v: T) => void];
}
