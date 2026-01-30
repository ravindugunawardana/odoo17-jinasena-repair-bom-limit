class MrpRepair(models.Model):
    _inherit = "mrp.repair"

    allowed_bom_product_ids = fields.Many2many(
        "product.product",
        compute="_compute_allowed_bom_product_ids",
        string="Allowed BoM Products",
    )

    @api.depends("product_id")
    def _compute_allowed_bom_product_ids(self):
        for repair in self:
            if repair.product_id:
                repair.allowed_bom_product_ids = repair._get_bom_components(repair.product_id)
            else:
                repair.allowed_bom_product_ids = False

    def _get_bom_components(self, product):
        """Recursively fetch all BoM components."""
        bom = self.env["mrp.bom"]._bom_find(product=product)
        if not bom:
            return self.env["product.product"]
        components = bom.bom_line_ids.mapped("product_id")
        for line in bom.bom_line_ids:
            components |= self._get_bom_components(line.product_id)
        return components

    @api.onchange("product_id")
    def _onchange_product_id(self):
        if not self.product_id:
            return {"warning": {"title": "No Product Selected", "message": "Please select a product to repair."}}
        self.allowed_bom_product_ids = self._get_bom_components(self.product_id)