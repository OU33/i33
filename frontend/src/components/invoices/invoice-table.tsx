import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Pagination } from "@/components/ui/pagination";
import { Table, Td, Th } from "@/components/ui/table";
import type { Invoice } from "@/lib/types";

export function InvoiceTable({
  rows,
  page,
  totalPages,
  onPage
}: {
  rows: Invoice[];
  page: number;
  totalPages: number;
  onPage: (p: number) => void;
}) {
  return (
    <div>
      <div className="overflow-x-auto rounded-lg border bg-white">
        <Table>
          <thead>
            <tr>
              <Th>Número</Th>
              <Th>Fecha</Th>
              <Th>Base</Th>
              <Th>IVA</Th>
              <Th>Total</Th>
              <Th>Estado</Th>
              <Th></Th>
            </tr>
          </thead>
          <tbody>
            {rows.map((invoice) => (
              <tr key={invoice.id}>
                <Td>{invoice.invoice_number}</Td>
                <Td>{invoice.issue_date}</Td>
                <Td>{invoice.base_amount}</Td>
                <Td>{invoice.vat_amount}</Td>
                <Td>{invoice.total_amount}</Td>
                <Td>
                  <Badge>{invoice.status}</Badge>
                </Td>
                <Td>
                  <Link className="underline" href={`/invoices/${invoice.id}`}>
                    Ver
                  </Link>
                </Td>
              </tr>
            ))}
          </tbody>
        </Table>
      </div>
      <Pagination page={page} total={totalPages} onPage={onPage} />
    </div>
  );
}
