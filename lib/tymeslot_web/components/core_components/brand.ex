defmodule TymeslotWeb.Components.CoreComponents.Brand do
  @moduledoc "Brand-related components (logos, marks) extracted from CoreComponents."
  use Phoenix.Component
  use Gettext, backend: TymeslotWeb.Gettext

  alias Tymeslot.Utils.Colour

  @spec product_name() :: String.t()
  def product_name,
    do: Application.get_env(:tymeslot, :brand_name, "The Don Transportation Services")

  @spec full_logo_path() :: String.t()
  def full_logo_path,
    do: Application.get_env(:tymeslot, :brand_logo_path, "/images/don/logo.png")

  @spec icon_path() :: String.t()
  def icon_path, do: Application.get_env(:tymeslot, :brand_icon_path, "/images/don/logo.png")

  @spec og_image_path() :: String.t()
  def og_image_path,
    do: Application.get_env(:tymeslot, :brand_og_image_path, "/images/don/hero.png")

  @spec accent() :: String.t()
  def accent do
    Application.get_env(:tymeslot, :brand_accent, "#896009")
    |> Colour.normalise_hex()
    |> case do
      nil -> "#896009"
      hex -> hex
    end
  end

  @spec tagline() :: String.t()
  def tagline,
    do:
      Application.get_env(
        :tymeslot,
        :brand_tagline,
        "Your delivery · Our priority · Your satisfaction"
      )

  @spec support_url() :: String.t() | nil
  def support_url, do: Application.get_env(:tymeslot, :brand_support_url)

  @spec terms_url() :: String.t() | nil
  def terms_url do
    Application.get_env(:tymeslot, :brand_terms_url) ||
      Application.get_env(:tymeslot, :legal_terms_url)
  end

  @spec privacy_url() :: String.t() | nil
  def privacy_url do
    Application.get_env(:tymeslot, :brand_privacy_url) ||
      Application.get_env(:tymeslot, :legal_privacy_url)
  end

  @doc "Scoped Tailwind palette overrides for the configured brand accent."
  @spec auth_style() :: String.t()
  def auth_style do
    accent = accent()

    "--color-turquoise-400: color-mix(in srgb, #{accent} 82%, white); " <>
      "--color-turquoise-500: color-mix(in srgb, #{accent} 92%, white); " <>
      "--color-turquoise-600: #{accent}; " <>
      "--color-turquoise-700: color-mix(in srgb, #{accent} 82%, black); " <>
      "--color-turquoise-800: color-mix(in srgb, #{accent} 65%, black); " <>
      "--color-turquoise-900: color-mix(in srgb, #{accent} 48%, black);"
  end

  @doc """
  Renders the configured product logo.

  ## Attributes
    * `mode` - Either :full (logo + text) or :icon (logo only). Defaults to :full.
    * `class` - Additional CSS classes for the container.
    * `img_class` - Additional CSS classes for the image element.
  """
  attr(:mode, :atom, default: :full, values: [:full, :icon])
  attr(:class, :string, default: nil)
  attr(:img_class, :string, default: "h-10")

  @spec logo(map()) :: Phoenix.LiveView.Rendered.t()
  def logo(assigns) do
    ~H"""
    <div class={["flex items-center", @class]}>
      <%= if @mode == :full do %>
        <img
          src={full_logo_path()}
          alt={product_name()}
          width="300"
          height="200"
          class={[@img_class, "w-auto object-contain don-brand-logo"]}
        />
      <% else %>
        <img
          src={icon_path()}
          alt={product_name()}
          width="200"
          height="200"
          class={[@img_class, "w-auto object-contain"]}
        />
      <% end %>
    </div>
    """
  end
end
