import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Users,
  UserPlus,
  Search,
  Filter,
  Eye,
  Edit2,
  UserX,
  FileText
} from 'lucide-react';
import { employeeService } from '../../services/employee.service';
import { Employee, CreateEmployeePayload } from '../../types/employee.types';
import { PaginationMeta } from '../../types/api.types';
import { DataTable, Column } from '../../components/common/DataTable';
import { Button } from '../../components/common/Button';
import { Badge } from '../../components/common/Badge';
import { EmployeeFormModal } from './components/EmployeeFormModal';
import { ConfirmDialog } from '../../components/common/ConfirmDialog';
import { formatDate, getComplianceTierColor } from '../../utils/formatters';
import { toast } from 'sonner';
import { useAuth } from '../../context/AuthContext';

export const EmployeeListPage: React.FC = () => {
  const navigate = useNavigate();
  const { isHR, isAdmin } = useAuth();

  const [employees, setEmployees] = useState<Employee[]>([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState<PaginationMeta>({
    total: 0,
    page: 1,
    per_page: 15,
    total_pages: 1,
    has_next: false,
    has_prev: false,
  });

  // Filters
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDept, setSelectedDept] = useState('');
  const [selectedStatus, setSelectedStatus] = useState('');

  // Modals
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [editingEmployee, setEditingEmployee] = useState<Employee | null>(null);
  const [deactivatingEmployee, setDeactivatingEmployee] = useState<Employee | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const fetchEmployees = useCallback(
    async (page = 1) => {
      try {
        setLoading(true);
        const res = await employeeService.getEmployees({
          query: searchQuery || undefined,
          department: selectedDept || undefined,
          status: selectedStatus || undefined,
          page,
          per_page: 15,
        });
        setEmployees(res.data);
        setPagination(res.pagination);
      } catch (err: any) {
        toast.error(err.message || 'Failed to fetch employees.');
      } finally {
        setLoading(false);
      }
    },
    [searchQuery, selectedDept, selectedStatus]
  );

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchEmployees(1);
    }, 250);
    return () => clearTimeout(timer);
  }, [fetchEmployees]);

  const handleCreateOrUpdate = async (data: CreateEmployeePayload) => {
    try {
      setIsSubmitting(true);
      if (editingEmployee) {
        await employeeService.updateEmployee(editingEmployee.employee_id, data);
        toast.success(`Employee ${editingEmployee.employee_id} updated successfully.`);
      } else {
        await employeeService.createEmployee(data);
        toast.success(`Employee ${data.employee_id} registered successfully.`);
      }
      setIsAddModalOpen(false);
      setEditingEmployee(null);
      await fetchEmployees(pagination.page);
    } catch (err: any) {
      toast.error(err.message || 'Action failed.');
      throw err;
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDeactivate = async () => {
    if (!deactivatingEmployee) return;
    try {
      setIsSubmitting(true);
      await employeeService.deactivateEmployee(deactivatingEmployee.employee_id);
      toast.success(`Employee ${deactivatingEmployee.employee_id} has been deactivated.`);
      setDeactivatingEmployee(null);
      await fetchEmployees(pagination.page);
    } catch (err: any) {
      toast.error(err.message || 'Deactivation failed.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const columns: Column<Employee>[] = [
    {
      header: 'Employee',
      cell: (emp) => (
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-black text-white font-bold text-xs flex items-center justify-center flex-shrink-0">
            {emp.employee_name.charAt(0)}
          </div>
          <div>
            <p className="font-bold text-black text-sm tracking-tight">{emp.employee_name}</p>
            <p className="text-xs text-neutral-400 font-medium">{emp.email}</p>
          </div>
        </div>
      ),
    },
    {
      header: 'ID',
      cell: (emp) => (
        <span className="font-mono text-xs font-semibold px-2.5 py-1 rounded-lg bg-neutral-100 text-neutral-800">
          {emp.employee_id}
        </span>
      ),
    },
    {
      header: 'Department / Role',
      cell: (emp) => (
        <div>
          <p className="font-semibold text-neutral-900 text-xs">{emp.department}</p>
          <p className="text-[11px] text-neutral-400">{emp.designation}</p>
        </div>
      ),
    },
    {
      header: 'Joining Date',
      cell: (emp) => <span className="text-xs text-neutral-600">{formatDate(emp.joining_date)}</span>,
    },
    {
      header: 'Compliance Score',
      align: 'center',
      cell: (emp) => {
        const score = emp.compliance?.compliance_score ?? 0;
        const tier = emp.compliance?.risk_classification ?? 'High Risk';
        const color = getComplianceTierColor(tier);
        return (
          <div className="flex flex-col items-center">
            <span
              className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold ${color.bg} ${color.text} border ${color.border}`}
            >
              <span className={`w-1.5 h-1.5 rounded-full ${color.pillBg}`} />
              {score}%
            </span>
            <span className="text-[10px] text-neutral-400 font-medium mt-0.5">{tier}</span>
          </div>
        );
      },
    },
    {
      header: 'Status',
      align: 'center',
      cell: (emp) => {
        const isActive = emp.employment_status === 'ACTIVE';
        return (
          <Badge variant={isActive ? 'success' : 'neutral'} dot>
            {emp.employment_status}
          </Badge>
        );
      },
    },
    {
      header: 'Actions',
      align: 'right',
      cell: (emp) => (
        <div className="flex items-center justify-end gap-1.5" onClick={(e) => e.stopPropagation()}>
          <button
            onClick={() => navigate(`/employees/${emp.employee_id}`)}
            className="w-8 h-8 rounded-full bg-neutral-100 hover:bg-neutral-200 text-neutral-700 flex items-center justify-center transition-colors"
            title="View Details"
          >
            <Eye className="w-4 h-4" />
          </button>

          {isHR && (
            <button
              onClick={() => {
                setEditingEmployee(emp);
                setIsAddModalOpen(true);
              }}
              className="w-8 h-8 rounded-full bg-neutral-100 hover:bg-neutral-200 text-neutral-700 flex items-center justify-center transition-colors"
              title="Edit Employee"
            >
              <Edit2 className="w-3.5 h-3.5" />
            </button>
          )}

          {isAdmin && emp.employment_status !== 'INACTIVE' && (
            <button
              onClick={() => setDeactivatingEmployee(emp)}
              className="w-8 h-8 rounded-full bg-rose-50 hover:bg-rose-100 text-rose-600 flex items-center justify-center transition-colors"
              title="Deactivate Employee"
            >
              <UserX className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-black tracking-tight">
            Workforce Directory
          </h2>
          <p className="text-xs text-neutral-500 font-semibold tracking-wide uppercase mt-1">
            Total {pagination.total} Registered Employees Across All Units
          </p>
        </div>

        {isHR && (
          <Button
            variant="primary"
            onClick={() => {
              setEditingEmployee(null);
              setIsAddModalOpen(true);
            }}
            icon={<UserPlus className="w-4 h-4" />}
          >
            Add Employee
          </Button>
        )}
      </div>

      {/* Filter and Search Bar */}
      <div className="samsung-card p-4 flex flex-col md:flex-row items-stretch md:items-center justify-between gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by Employee ID, Name, or Email..."
            className="w-full bg-[#FAFAFC] text-sm text-black rounded-2xl border border-neutral-200 pl-10 pr-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-samsung-blue/20 focus:border-samsung-blue placeholder:text-neutral-400"
          />
        </div>

        <div className="flex items-center gap-2.5">
          <select
            value={selectedDept}
            onChange={(e) => setSelectedDept(e.target.value)}
            className="bg-[#FAFAFC] text-xs font-semibold text-black rounded-2xl border border-neutral-200 px-3.5 py-2.5 focus:outline-none focus:ring-2 focus:ring-samsung-blue/20 cursor-pointer"
          >
            <option value="">All Departments</option>
            <option value="Engineering">Engineering</option>
            <option value="Finance">Finance</option>
            <option value="Human Resources">Human Resources</option>
            <option value="Operations">Operations</option>
            <option value="Product">Product</option>
            <option value="Sales">Sales</option>
          </select>

          <select
            value={selectedStatus}
            onChange={(e) => setSelectedStatus(e.target.value)}
            className="bg-[#FAFAFC] text-xs font-semibold text-black rounded-2xl border border-neutral-200 px-3.5 py-2.5 focus:outline-none focus:ring-2 focus:ring-samsung-blue/20 cursor-pointer"
          >
            <option value="">All Statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="PROBATION">Probation</option>
            <option value="INACTIVE">Inactive</option>
          </select>
        </div>
      </div>

      {/* Main Employee Table */}
      <DataTable
        columns={columns}
        data={employees}
        isLoading={loading}
        pagination={pagination}
        onPageChange={(page) => fetchEmployees(page)}
        onRowClick={(emp) => navigate(`/employees/${emp.employee_id}`)}
        emptyTitle="No Employees Match Criteria"
        emptyDescription="Adjust your search query or department filter, or register a new employee above."
      />

      {/* Modals */}
      <EmployeeFormModal
        isOpen={isAddModalOpen}
        onClose={() => {
          setIsAddModalOpen(false);
          setEditingEmployee(null);
        }}
        onSubmit={handleCreateOrUpdate}
        initialData={editingEmployee}
        isLoading={isSubmitting}
      />

      <ConfirmDialog
        isOpen={Boolean(deactivatingEmployee)}
        onClose={() => setDeactivatingEmployee(null)}
        onConfirm={handleDeactivate}
        title="Deactivate Employee Record"
        message={`Are you sure you want to deactivate ${deactivatingEmployee?.employee_name} (${deactivatingEmployee?.employee_id})? Their employment status will be marked as INACTIVE.`}
        confirmLabel="Deactivate"
        isDestructive
        isLoading={isSubmitting}
      />
    </div>
  );
};
