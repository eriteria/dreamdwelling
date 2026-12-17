import { useEffect, useState } from "react";
import { useRouter } from "next/router";
import Head from "next/head";
import Image from "next/image";
import dynamic from "next/dynamic";
import Layout from "@/components/Layout";
import { useAppDispatch, useAppSelector } from "@/app/store";
import { fetchPropertyById } from "@/features/properties/propertiesSlice";
import {
  addFavorite,
  removeFavorite,
} from "@/features/favorites/favoritesSlice";
import { formatAddress, formatPrice } from "@/lib/format";

const PropertyMapMapbox = dynamic(
  () => import("@/components/PropertyMapMapbox"),
  { ssr: false }
);

export default function PropertyDetailPage() {
  const router = useRouter();
  const { id } = router.query;
  const dispatch = useAppDispatch();

  const { property, isLoading, error } = useAppSelector(
    (state) => state.properties
  );
  const { isAuthenticated } = useAppSelector((state) => state.auth);
  const { favorites } = useAppSelector((state) => state.favorites);

  const [selectedImage, setSelectedImage] = useState(0);

  // Check if property is in favorites
  const isFavorite = favorites.some((fav) => fav.id === property?.id);

  useEffect(() => {
    if (id && typeof id === "string") {
      const propertyId = Number(id);
      if (!isNaN(propertyId)) {
        dispatch(fetchPropertyById(propertyId));
      } else {
        console.error("Invalid property ID:", id);
      }
    }
  }, [dispatch, id]);

  const handleFavoriteToggle = () => {

    if (!isAuthenticated) {
      router.push("/login");
      return;
    }

    if (property) {
      if (isFavorite) {
        dispatch(removeFavorite(property.id));
      } else {
        dispatch(addFavorite(property.id));
      }
    }
  };

  const formatDate = (dateString: string) => {
    if (!dateString) return "Date not available";

    const date = new Date(dateString);
    if (isNaN(date.getTime())) return "Date not available";

    return new Intl.DateTimeFormat("en-NG", {
      year: "numeric",
      month: "long",
      day: "numeric",
    }).format(date);
  };

  if (isLoading) {
    return (
      <Layout>
        <div className="container mx-auto px-4 py-16 flex justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="mt-4 text-gray-600 dark:text-gray-400 transition-colors duration-300">
              Loading property details...
            </p>
          </div>
        </div>
      </Layout>
    );
  }

  if (error) {
    return (
      <Layout>
        <div className="container mx-auto px-4 py-16">
          <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 px-4 py-3 rounded-md transition-colors duration-300">
            <p>Error loading property details: {error}</p>
            <button
              onClick={() => router.back()}
              className="mt-2 text-blue-600 dark:text-blue-400 underline transition-colors duration-300"
            >
              Go back
            </button>
          </div>
        </div>
      </Layout>
    );
  }

  if (!property) {
    return (
      <Layout>
        <div className="container mx-auto px-4 py-16 flex justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="mt-4 text-gray-600 dark:text-gray-400 transition-colors duration-300">
              Loading...
            </p>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <Head>
        <title>{property?.title || "Property"} | DreamDwelling</title>
        <meta
          name="description"
          content={property?.description?.slice(0, 160) || "Property details"}
        />
      </Head>

      <div className="container mx-auto px-4 py-8">
        {/* Breadcrumbs */}
        <div className="flex text-sm text-gray-500 dark:text-gray-400 mb-4 transition-colors duration-300">
          <span
            onClick={() => router.push("/")}
            className="cursor-pointer hover:text-blue-600 dark:hover:text-blue-400 transition-colors duration-300"
          >
            Home
          </span>
          <span className="mx-2">/</span>
          <span
            onClick={() => router.push("/properties")}
            className="cursor-pointer hover:text-blue-600 dark:hover:text-blue-400 transition-colors duration-300"
          >
            Properties
          </span>
          <span className="mx-2">/</span>
          <span className="text-gray-700 dark:text-gray-300 transition-colors duration-300">
            {property?.title || "Property"}
          </span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2">
            {/* Property Images */}
            <div className="mb-6">
              {property?.images && property.images.length > 0 ? (
                <>
                  {/* Main image */}
                  <div className="relative h-96 mb-4 rounded-lg overflow-hidden">
                    <Image
                      src={property.images[selectedImage]?.image || ""}
                      alt={`${property?.title || "Property"} - Image ${
                        selectedImage + 1
                      }`}
                      fill
                      className="object-cover"
                      unoptimized={true}
                      priority={selectedImage === 0}
                    />
                  </div>

                  {/* Thumbnail gallery */}
                  {property.images.length > 1 && (
                    <div className="grid grid-cols-5 gap-2">
                      {property.images.map((image, index) => (
                        <div
                          key={index}
                          onClick={() => setSelectedImage(index)}
                          className={`relative h-20 rounded-md overflow-hidden cursor-pointer ${
                            selectedImage === index
                              ? "ring-2 ring-blue-500"
                              : ""
                          }`}
                        >
                          <Image
                            src={image.image}
                            alt={`${
                              property?.title || "Property"
                            } - Thumbnail ${index + 1}`}
                            fill
                            className="object-cover"
                            unoptimized={true}
                          />
                        </div>
                      ))}
                    </div>
                  )}
                </>
              ) : (
                <div className="h-96 bg-gray-200 flex items-center justify-center rounded-lg">
                  <span className="text-gray-400">No images available</span>
                </div>
              )}
            </div>

            {/* Property Details */}
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-8 transition-colors duration-300">
              <h1 className="text-3xl font-bold text-gray-800 dark:text-white mb-2">
                {property?.title || "Loading..."}
              </h1>
              <p className="text-gray-600 dark:text-gray-400 mb-4">
                {formatAddress(property)}
              </p>

              <div className="flex items-center mb-6">
                <span className="text-3xl font-bold text-blue-600">
                  {property?.price
                    ? formatPrice(property.price)
                    : "Price not available"}
                </span>
                {property?.listing_type === "rent" && (
                  <span className="text-gray-500 ml-1">/year</span>
                )}
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                <div className="text-center p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                  <p className="text-gray-500 dark:text-gray-400">Bedrooms</p>
                  <p className="text-xl font-semibold text-gray-900 dark:text-white">
                    {property?.bedrooms || 0}
                  </p>
                </div>
                <div className="text-center p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                  <p className="text-gray-500 dark:text-gray-400">Bathrooms</p>
                  <p className="text-xl font-semibold text-gray-900 dark:text-white">
                    {Number(property.bathrooms)}
                  </p>
                </div>
                <div className="text-center p-3 bg-gray-50 dark:bg-gray-700 rounded-lg transition-colors duration-300">
                  <p className="text-gray-500 dark:text-gray-400 transition-colors duration-300">
                    Area
                  </p>
                  <p className="text-xl font-semibold text-gray-900 dark:text-white transition-colors duration-300">
                    {property.square_feet.toLocaleString()} sqft
                  </p>
                </div>
                <div className="text-center p-3 bg-gray-50 dark:bg-gray-700 rounded-lg transition-colors duration-300">
                  <p className="text-gray-500 dark:text-gray-400 transition-colors duration-300">
                    Year Built
                  </p>
                  <p className="text-xl font-semibold text-gray-900 dark:text-white transition-colors duration-300">
                    {property?.year_built || "N/A"}
                  </p>
                </div>
              </div>

              <h2 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white transition-colors duration-300">
                Description
              </h2>
              <p className="text-gray-700 dark:text-gray-300 mb-6 whitespace-pre-line transition-colors duration-300">
                {property?.description || "Description loading..."}
              </p>

              <h2 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white transition-colors duration-300">
                Features
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 mb-6">
                {property.features.map(({ name: feature }, index) => (
                  <div key={index} className="flex items-center">
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      className="h-5 w-5 text-green-500 mr-2"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M5 13l4 4L19 7"
                      />
                    </svg>
                    <span className="text-gray-900 dark:text-white transition-colors duration-300">
                      {feature}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Map */}
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-8 transition-colors duration-300">
              <h2 className="text-xl font-semibold mb-4 text-gray-900 dark:text-white">Location</h2>
              <PropertyMapMapbox
                properties={[
                  {
                    ...property,
                    price: Number(property.price),
                    bathrooms: Number(property.bathrooms),
                    latitude: property.location.coordinates[1],
                    longitude: property.location.coordinates[0],
                    address_line1: property.address_line1,
                    address_line2: property.address_line2,
                    city: property.city,
                    state: property.state,
                    property_type: property.property_type.name,
                  },
                ]}
                height="384px"
              />
            </div>
          </div>

          {/* Sidebar */}
          <div className="lg:col-span-1">
            {/* Agent */}
            <div className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg shadow-md p-6 mb-6">
              <h3 className="text-xl font-semibold mb-4 text-gray-900 dark:text-white">Listed by</h3>

              {property.listed_by && (
                <div className="flex items-center">
                  <div className="w-12 h-12 rounded-full bg-blue-600 text-white font-medium flex items-center justify-center mr-3">
                    {property.listed_by.first_name.charAt(0)}
                    {property.listed_by.last_name.charAt(0)}
                  </div>
                  <div>
                    <p className="font-semibold">
                      {property.listed_by.first_name}{" "}
                      {property.listed_by.last_name}
                    </p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">{property.listed_by.brokerage}</p>
                  </div>
                </div>
              )}

            </div>

            {/* Actions */}
            <div className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg shadow-md p-6 mb-6">
              <h3 className="text-lg font-semibold mb-4">Actions</h3>

              <div className="space-y-3">
                <button
                  onClick={handleFavoriteToggle}
                  className="w-full flex items-center justify-center px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md hover:bg-gray-50 dark:hover:bg-gray-700"
                >
                  {isFavorite ? (
                    <>
                      <svg
                        xmlns="http://www.w3.org/2000/svg"
                        className="h-5 w-5 text-red-500 mr-2"
                        viewBox="0 0 20 20"
                        fill="currentColor"
                      >
                        <path
                          fillRule="evenodd"
                          d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z"
                          clipRule="evenodd"
                        />
                      </svg>
                      <span>Remove from Favorites</span>
                    </>
                  ) : (
                    <>
                      <svg
                        xmlns="http://www.w3.org/2000/svg"
                        className="h-5 w-5 text-gray-400 mr-2"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
                        />
                      </svg>
                      <span>Add to Favorites</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Property Details Table */}
            <div className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg shadow-md p-6">
              <h3 className="text-lg font-semibold mb-4">Property Details</h3>

              <table className="w-full text-sm">
                <tbody>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <td className="py-2 text-gray-600 dark:text-gray-400">Property ID</td>
                    <td className="py-2 text-right">{property.id}</td>
                  </tr>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <td className="py-2 text-gray-600 dark:text-gray-400">Property Type</td>
                    <td className="py-2 text-right">
                      {property.property_type.name}
                    </td>
                  </tr>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <td className="py-2 text-gray-600 dark:text-gray-400">Listing Type</td>
                    <td className="py-2 text-right capitalize">
                      {property.listing_type || "N/A"}
                    </td>
                  </tr>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <td className="py-2 text-gray-600 dark:text-gray-400">Year Built</td>
                    <td className="py-2 text-right">
                      {property.year_built || "N/A"}
                    </td>
                  </tr>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <td className="py-2 text-gray-600 dark:text-gray-400">Square Feet</td>
                    <td className="py-2 text-right">
                      {property.square_feet || "N/A"}
                    </td>
                  </tr>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <td className="py-2 text-gray-600 dark:text-gray-400">Lot Size</td>
                    <td className="py-2 text-right">
                      {property.lot_size || "N/A"}
                    </td>
                  </tr>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <td className="py-2 text-gray-600 dark:text-gray-400">Parking</td>
                    <td className="py-2 text-right">
                      {property?.parking_spaces || 0} spaces
                    </td>
                  </tr>
                  <tr>
                    <td className="py-2 text-gray-600 dark:text-gray-400">Listed On</td>
                    <td className="py-2 text-right">
                      {property?.created_at
                        ? formatDate(property.created_at)
                        : "Date not available"}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
