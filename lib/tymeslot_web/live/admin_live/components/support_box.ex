defmodule TymeslotWeb.AdminLive.Components.SupportBox do
  @moduledoc """
  Per-instance support details and admin alert status shown below admin tabs.
  """

  use TymeslotWeb, :html
  use Gettext, backend: TymeslotWeb.Gettext

  alias TymeslotWeb.Components.CoreComponents.Brand

  attr :alerts_ready, :boolean,
    required: true,
    doc: "Admin alerts are enabled and have a recipient"

  @spec support_box(map()) :: Phoenix.LiveView.Rendered.t()
  def support_box(assigns) do
    assigns = assign(assigns, :support_url, Brand.support_url())

    ~H"""
    <.card
      id="admin-support-box"
      tag="aside"
      class="mt-12"
      icon="hero-heart"
      title={dgettext("dashboard_admin", "Support %{brand}", brand: Brand.product_name())}
      description={dgettext("dashboard_admin", "Help and system alerts for this installation.")}
    >
      <ul class="grid gap-6 sm:grid-cols-3">
        <.ask
          :if={@support_url}
          id="support-contact"
          icon="hero-lifebuoy"
          title={dgettext("dashboard_admin", "Contact %{brand} support", brand: Brand.product_name())}
          body={Brand.tagline()}
        >
          <.action_link
            href={@support_url}
            target="_blank"
            rel="noopener noreferrer"
            variant={:secondary}
            size={:sm}
          >
            {dgettext("dashboard_admin", "Get support")}
          </.action_link>
        </.ask>

        <.ask
          :if={!@alerts_ready}
          id="support-report"
          icon="hero-bell-alert"
          title={dgettext("dashboard_admin", "Turn on admin alerts")}
          body={
            dgettext(
              "dashboard_admin",
              "Receive an email when a critical issue occurs on this installation."
            )
          }
        >
          <.action_link navigate={~p"/admin/email"} variant={:secondary} size={:sm}>
            {dgettext("dashboard_admin", "Set up alerts")}
          </.action_link>
        </.ask>

        <.ask
          :if={@alerts_ready}
          id="support-alerts-active"
          icon="hero-check-circle"
          title={dgettext("dashboard_admin", "Admin alerts are active")}
          body={
            dgettext(
              "dashboard_admin",
              "Critical issues are sent to the configured alert recipient."
            )
          }
        >
          <.action_link navigate={~p"/admin/email"} variant={:secondary} size={:sm}>
            {dgettext("dashboard_admin", "Manage alerts")}
          </.action_link>
        </.ask>
      </ul>
    </.card>
    """
  end

  attr :id, :string, required: true
  attr :icon, :string, required: true
  attr :title, :string, required: true
  attr :body, :string, required: true
  slot :inner_block, required: true

  defp ask(assigns) do
    ~H"""
    <li id={@id} class="flex flex-col items-start gap-3">
      <.icon name={@icon} class="w-6 h-6 text-turquoise-600" />
      <div class="flex-1">
        <h3 class="text-token-base font-black text-tymeslot-900 tracking-tight">{@title}</h3>
        <p class="mt-1 text-token-sm text-tymeslot-600 font-medium leading-relaxed">{@body}</p>
      </div>
      {render_slot(@inner_block)}
    </li>
    """
  end
end
