defmodule TymeslotWeb.BrandManifestController do
  @moduledoc "Serves per-instance browser and home-screen branding assets."

  use TymeslotWeb, :controller

  alias TymeslotWeb.Components.CoreComponents.Brand

  @doc "Returns the web app manifest using the active instance brand settings."
  def manifest(conn, _params) do
    json(conn, %{
      name: Brand.product_name(),
      short_name: String.slice(Brand.product_name(), 0, 12),
      description: Brand.tagline(),
      start_url: "/",
      scope: "/",
      display: "standalone",
      background_color: "#ffffff",
      theme_color: Brand.accent(),
      icons: [
        %{
          src: Brand.icon_path(),
          sizes: "512x512",
          type: icon_mime_type(Brand.icon_path()),
          purpose: "any"
        }
      ]
    })
    |> put_resp_header("cache-control", "public, max-age=300")
  end

  @doc "Redirects the conventional favicon URL to this instance's configured icon."
  def favicon(conn, _params) do
    conn
    |> put_resp_header("cache-control", "public, max-age=300")
    |> put_resp_header("location", Brand.icon_path())
    |> send_resp(302, "")
  end

  defp icon_mime_type(path) do
    case Path.extname(URI.parse(path).path || "") do
      ".svg" -> "image/svg+xml"
      ".webp" -> "image/webp"
      ".jpg" -> "image/jpeg"
      ".jpeg" -> "image/jpeg"
      _png -> "image/png"
    end
  end
end
