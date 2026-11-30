"""The recorder's messages in their documented, versioned form
(``docs/design/PROTOCOL.md``): what any reader can rely on without
Proccoli's device classes, in any language, on any machine.

``messages`` builds them (the recorder); ``reader`` reads them (``--watch``,
the browser view). Display-free, and neither imports a device class.
"""

VERSION = (1, 1)
