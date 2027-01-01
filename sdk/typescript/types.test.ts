/** Compiled by `npm test` and never run: consumers must be able to read the display fields without casts. */
import type {Mission, Product, ProductDetails, Sellable} from "./index.js";

export async function searchLabels(client: Sellable): Promise<string[]> {
  return (await client.search("notebook")).map(p => `${p.name}: ${p.price} (${p.currency ?? "INR"}), ${p.rating ?? "unrated"}`);
}

export async function productPage(client: Sellable, sku: string): Promise<string> {
  const {name, price, description, attributes, compatible_with, policies} = await client.getProduct(sku);
  return [name, price, description ?? "", attributes?.material ?? "", ...(compatible_with ?? []),
    policies?.return_days ?? ""].join("\n");
}

export async function balances(client: Sellable): Promise<string[]> {
  return (await client.missions()).map(m =>
    `${m.intent}: ${m.remaining} of ${m.budget} left, ${m.pending} pending, ${m.max_item_price ?? "no"} item limit`);
}

const product = {sku: "PAD-21", name: "Notebook", category: "office", price_paise: 27500, price: "₹275.00",
  rating: null, stock_left: 10};
export const withoutCurrency: Product = product;
export const withCurrency: Product = {...product, currency: "USD", price: "$275.00"};
export const withoutDetails: ProductDetails = product;

const mission = {mission_id: "M-1", intent: "Office supplies", status: "active", budget: "₹1,000.00",
  spent: "₹0.00", pending: "₹0.00", remaining: "₹1,000.00", remaining_paise: 100000,
  allowed_categories: ["office"], forbidden_categories: [], expires_in_minutes: 60};
export const missionWithoutCurrency: Mission = mission;
export const missionWithCurrency: Mission = {...mission, currency: "USD", confirm_over: "$50.00"};

// @ts-expect-error A search result has no description: that comes from getProduct.
export const searchDescription = (p: Product) => p.description;
// @ts-expect-error The currency may be missing, so it is not always a string.
export const currencyOf = (p: Product): string => p.currency;
