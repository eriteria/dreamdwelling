import { render, screen } from "@testing-library/react";
import { PopupCard } from "@/components/PopupCard";

const property = {
  id: 1,
  title: "Test Home",
  price: 85000000,
  latitude: 6.512,
  longitude: 3.379,
  address_line1: "12 Montgomery Road",
  address_line2: "Yaba",
  city: "Lagos",
  state: "Lagos",
  property_type: "house",
  bedrooms: 3,
  bathrooms: 2,
  square_feet: 1500,
  listing_type: "sale",
  status: "available",
  primary_image: "https://picsum.photos/400/300",
};

describe("PopupCard", () => {
  it("renders property details", () => {
    render(<PopupCard property={property as any} />);
    expect(screen.getByText("Test Home")).toBeInTheDocument();
    expect(screen.getByText(/₦85,000,000/)).toBeInTheDocument();
    expect(screen.getByText(/3 bed/)).toBeInTheDocument();
    expect(screen.getByText("12 Montgomery Road, Yaba, Lagos")).toBeInTheDocument();
  });
});
