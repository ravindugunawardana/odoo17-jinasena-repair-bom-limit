from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestRepairBomLimit(TransactionCase):
    """
    Test cases for ensuring that only components from the Bill of Materials (BOM)
    are allowed in repair orders.
    """

    def setUp(self):
        super(TestRepairBomLimit, self).setUp()
        # References to products
        self.product = self.env.ref("product.product_product_4")
        self.component = self.env.ref("product.product_product_5")
        self.invalid_component = self.env.ref("product.product_product_6")

        # Create a BOM for the product
        self.bom = self.env["mrp.bom"].create({
            "product_tmpl_id": self.product.product_tmpl_id.id,
            "bom_line_ids": [(0, 0, {"product_id": self.component.id, "product_qty": 1})]
        })

    def test_allow_bom_component(self):
        """
        Test that a component from the BOM can be added to a repair order.
        """
        repair = self.env["mrp.repair"].create({
            "product_id": self.product.id,
        })

        repair_line = self.env["mrp.repair.line"].create({
            "repair_id": repair.id,
            "product_id": self.component.id,
            "product_uom_qty": 1,
        })

        # Assert that the repair line was created successfully
        self.assertEqual(repair_line.product_id, self.component)
        self.assertEqual(repair_line.product_uom_qty, 1)

    def test_block_non_bom_component(self):
        """
        Test that a component not in the BOM cannot be added to a repair order.
        """
        repair = self.env["mrp.repair"].create({
            "product_id": self.product.id,
        })

        # Assert that adding a non-BOM component raises a ValidationError
        with self.assertRaises(ValidationError):
            self.env["mrp.repair.line"].create({
                "repair_id": repair.id,
                "product_id": self.invalid_component.id,
                "product_uom_qty": 1,
            })
