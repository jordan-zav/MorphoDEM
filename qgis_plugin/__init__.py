def classFactory(iface):
    from .morphodem_rrim_plugin import MorphoDEMRRIMPlugin
    return MorphoDEMRRIMPlugin(iface)