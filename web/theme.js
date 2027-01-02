// The visitor picks light or dark once, on any agespinoza.com page, and a small cookie carries the choice here.
// Without a choice, the page follows the device. Loaded before the styles, so the page never flashes the other look.
{
  const apply = () => {
    const choice = document.cookie.match(/(?:^|; )ae-theme=(light|dark)(?:;|$)/)?.[1];
    document.documentElement.style.colorScheme = choice ?? "";
  };
  apply();
  // The choice may have changed in another tab.
  document.addEventListener("visibilitychange", apply);
}
