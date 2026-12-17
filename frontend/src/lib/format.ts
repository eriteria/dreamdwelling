interface Address {
  address_line1: string;
  address_line2?: string;
  city: string;
  state: string;
}

export function formatPrice(price: number) {
  return new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    currencyDisplay: "narrowSymbol",
    maximumFractionDigits: 0,
  }).format(price);
}

// "12 Cairo Street, Wuse 2, Abuja, FCT", but "Lagos" only once
export function formatAddress(home: Address) {
  const parts = [home.address_line1, home.address_line2, home.city, home.state];
  return parts
    .filter((part, i) => part && parts.indexOf(part) === i)
    .join(", ");
}
